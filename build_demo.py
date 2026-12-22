"""Build a self-contained five-slide presentation from the project algorithms."""
import re
import cv2
import numpy as np
from lab import ROOT, sample, png, filters, corners


def scores(rgb):
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    return cv2.cornerHarris(np.float32(gray), blockSize=2, ksize=3, k=0.04)


def relative_peak(rgb):
    response = scores(rgb)
    return 100 * float(response[:, 150:].max()) / float(response.max())


def noisy_sample():
    # Shared intensity perturbation across RGB channels, with 8-bit saturation.
    noise = np.random.default_rng(376).normal(0, 12, (300, 300, 1))
    return np.clip(np.rint(sample('Contrast') + noise), 0, 255).astype(np.uint8)


def build():
    grid = sample('Grid')
    board, centers = corners(grid)
    response = scores(grid)
    peaks = (response > 0.01 * response.max()) & (response == cv2.dilate(response, None))
    contrast = sample('Contrast')
    mean, sharp = filters(contrast)
    dirty = noisy_sample()
    data = dict(PLAIN=png(grid), BOARD=png(board), NUM=len(centers),
                RAW=int(peaks.sum()), INPUT=png(contrast[76:224]),
                PEAK=f'{relative_peak(contrast):.2f}', NEW=f'{relative_peak(sharp):.2f}',
                AVG=f'{relative_peak(mean):.2f}', NOISE=png(dirty))
    letters = sample('Letters')
    for key, im, pixel in zip(('A', 'B', 'C'), (letters, *filters(letters)),
                              (contrast, mean, sharp)):
        data[key] = png(cv2.resize(im[130:166, 78:142], (640, 360),
                                   interpolation=cv2.INTER_NEAREST))
        data[key+'VAL'] = int(pixel[150, 165, 0])
    for key, im, cutoff in [('LOW', contrast, 1), ('HIGH', contrast, 10),
                            ('MEAN', mean, 10), ('SHARP', sharp, 10),
                            ('DIRTY', filters(dirty)[1], 10)]:
        marked, points = corners(im, cutoff)
        # Keep the full frame for the noise example so every detection is visible.
        data[key] = png(marked if key == 'DIRTY' else marked[76:224])
        data[key+'N'] = len(points)
    data['CLEAN'] = png(corners(sharp, 10)[0])
    template = (ROOT / 'presentation.template').read_text(encoding='utf-8')
    html = re.sub(r'\{\{([A-Z]+)\}\}', lambda m: str(data[m[1]]), template)
    (ROOT / 'Presentation.html').write_text(html, encoding='utf-8')


if __name__ == '__main__':
    build()
