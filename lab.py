"""Local demo. Only the HTML interface and image operations are served."""
import base64
import json
import webbrowser
from urllib.parse import parse_qs, urlsplit
import noise_study as study
from photo_lab import SOURCES, analyze
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
from PIL import Image, ImageOps
import cv2
import numpy as np
from processing import ROOT, filters, generate_sample_image
from corner_detection import corners, generate_checkerboard


def sample(name):
    if name == 'Grid':
        return generate_checkerboard()
    if name == 'Letters':
        return generate_sample_image()
    if name == 'Contrast':
        return study.contrast()
    raise ValueError('Unknown example')


def decode(raw):
    with Image.open(BytesIO(raw), formats=['PNG', 'JPEG']) as image:
        if image.width*image.height > 24000000 or min(image.size) < 8:
            raise ValueError('Unsupported dimensions')
        image.thumbnail((900, 900))
        return np.asarray(ImageOps.exif_transpose(image).convert('RGB'))


def png(rgb):
    ok, data = cv2.imencode('.png', cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    if not ok:
        raise ValueError('PNG encoding failed')
    return 'data:image/png;base64,' + base64.b64encode(data).decode()


def run(rgb, size, strength, percent, source):
    mean, sharp = filters(rgb, size, strength)
    views = dict(Original=rgb, Mean=mean, Sharpened=sharp)
    marked, points = corners(views[source], percent)
    views['Harris'] = marked
    return dict(images={key: png(im) for key, im in views.items()}, count=len(points))


class Handler(BaseHTTPRequestHandler):
    def reply(self, data, mime):
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == '/noise':
            return self.reply((ROOT / 'noise.html').read_bytes(), 'text/html; charset=utf-8')
        if url.path == '/noise/results':
            try:
                query = parse_qs(url.query)
                sigma = int(query['sigma'][0])
                seed = int(query['seed'][0])
                if sigma not in study.LEVELS or seed not in study.SEEDS:
                    return self.send_error(400)
            except (KeyError, ValueError):
                return self.send_error(400)
            data = study.noisy_sample(sigma, seed)
            examples = [dict(name=name, image=png(image), **result)
                        for name, image, result in study.evaluate(data)]
            result = dict(examples=examples, averages=study.averages(sigma))
            return self.reply(json.dumps(result).encode(), 'application/json')
        if url.path == '/photos':
            return self.reply((ROOT / 'photos.html').read_bytes(), 'text/html; charset=utf-8')
        if url.path == '/analyze':
            try:
                query = parse_qs(url.query)
                name, threshold = query['scene'][0], int(query['threshold'][0])
                result, rgb, mask = analyze(name, threshold)
                if query.get('images') == ['1']:
                    filename, author, title = SOURCES[name]
                    result.update(photo='data:image/jpeg;base64,' + base64.b64encode(
                        (ROOT / filename).read_bytes()).decode(),
                        mask=png(cv2.cvtColor(mask, cv2.COLOR_GRAY2RGB)),
                        author=author, url='https://commons.wikimedia.org/wiki/File:' + title)
                return self.reply(json.dumps(result).encode(), 'application/json')
            except (KeyError, ValueError, OSError, cv2.error):
                return self.send_error(400)
        if self.path == '/slides':
            return self.reply((ROOT / 'Presentation.html').read_bytes(), 'text/html; charset=utf-8')
        if self.path != '/':
            return self.send_error(404)
        self.reply((ROOT / 'lab.html').read_bytes(), 'text/html; charset=utf-8')

    def do_POST(self):
        if self.path != '/run' or self.headers.get('Content-Type') != 'application/octet-stream':
            return self.send_error(400)
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if not 0 <= n <= 10000000:
                return self.send_error(413)
            rgb = decode(self.rfile.read(n)) if n else sample(self.headers['Sample'])
            result = run(rgb, int(self.headers['Size']), float(self.headers['Strength']),
                         float(self.headers['Percent']), self.headers['Source'])
        except (OSError, TypeError, ValueError, KeyError, Image.DecompressionBombError, cv2.error):
            return self.send_error(400)
        self.reply(json.dumps(result).encode(), 'application/json')


if __name__ == '__main__':
    with HTTPServer(('127.0.0.1', 0), Handler) as server:
        url = f'http://127.0.0.1:{server.server_port}/'
        print(url, flush=True)
        webbrowser.open(url)
        server.serve_forever()
