"""Rebuild the offline presentation from the same arrays used by the UI."""
from lab import sample, png, filters, corners, ROOT
import cv2


def image(rgb):
    return '<img alt="Experiment output" src="' + png(rgb) + '">'


def row(items):
    return '<div class="row">' + ''.join(
        f'<figure>{image(im)}<figcaption>{title}</figcaption></figure>'
        for im, title in items) + '</div>'


def detection(im, threshold):
    output, points = corners(im, threshold)
    return output, f'{threshold}% threshold, {len(points)} groups'


def build():
    grid = sample('Grid')
    marked, points = corners(grid)
    letters = sample('Letters')
    contrast = sample('Contrast')
    sharp = filters(contrast)[1]
    crops = [(cv2.resize(im[133:169, 85:121], (360, 360), interpolation=cv2.INTER_NEAREST), title)
             for im, title in zip((letters, *filters(letters)), ('Original', '3 × 3 mean', 'Sharpened'))]
    html = (ROOT / 'presentation.template').read_text(encoding='utf8')
    replacements = {
        'COVER': image(contrast),
        'CROPS': row(crops),
        'BOARD': image(marked),
        'NUM': str(len(points)),
        'PAIR': row([detection(contrast, 1), detection(contrast, 10)]),
        'RESULT': row([(corners(contrast, 10)[0], 'Original'),
                       (corners(sharp, 10)[0], 'Sharpened')]),
        'PLAIN': image(grid),
        'COUNT': str(len(corners(sharp, 10)[1])),
    }
    for key, value in replacements.items():
        html = html.replace('{{' + key + '}}', value)
    (ROOT / 'Presentation.html').write_text(html, encoding='utf8')


if __name__ == '__main__':
    build()
