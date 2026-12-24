"""Evaluate Harris localization on paired noise samples of two known squares."""
import csv
import sys
from functools import lru_cache

import numpy as np

from corner_detection import corners
from processing import filters

LEVELS = (0, 6, 12, 18)
SEEDS = range(376, 396)
METHODS = ('Original', 'Mean only', 'Sharpen only', 'Mean then sharpen')
# Pixel centers at the endpoints of the two filled regions.
REFERENCE = tuple((x, y) for x in (25, 134, 165, 274) for y in (95, 204))
RADIUS = 5


def contrast():
    rgb = np.full((300, 300, 3), 30, np.uint8)
    rgb[95:205, 25:135] = 230
    rgb[95:205, 165:275] = 130
    return rgb


def noisy_sample(sigma=12, seed=376):
    """Use the same perturbation in every channel, as in slide five."""
    rgb = contrast()
    noise = np.random.default_rng(seed).normal(0, sigma, (*rgb.shape[:2], 1))
    return np.clip(np.rint(rgb + noise), 0, 255).astype(np.uint8)


def match(points):
    """Reference disks are disjoint. Keep the nearest detection in each disk."""
    points = np.asarray(points, dtype=int).reshape(-1, 2)
    selected = np.zeros(len(points), dtype=bool)
    missed = []
    for x, y in REFERENCE:
        distance2 = ((points - (x, y)) ** 2).sum(axis=1)
        if len(points) and distance2.min() <= RADIUS ** 2:
            selected[distance2.argmin()] = True
        else:
            missed.append([x, y])
    return dict(matched=points[selected].tolist(), extra=points[~selected].tolist(),
                missed=missed)


def evaluate(rgb):
    mean, sharp = filters(rgb, size=3, strength=1)
    _, combined = filters(mean, size=3, strength=1)
    for name, image in zip(METHODS, (rgb, mean, sharp, combined)):
        _, points = corners(image, percent=10)
        yield name, image, match(points)


def trials(sigma):
    for seed in SEEDS:
        for name, _, result in evaluate(noisy_sample(sigma, seed)):
            yield (sigma, seed, name, len(result['matched']), len(result['extra']),
                   len(result['missed']))


@lru_cache(maxsize=len(LEVELS))
def averages(sigma):
    totals = {name: np.zeros(3, dtype=int) for name in METHODS}
    for _, _, name, *counts in trials(sigma):
        totals[name] += counts
    return {name: (counts / len(SEEDS)).tolist() for name, counts in totals.items()}


if __name__ == '__main__':
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(('sigma', 'seed', 'method', 'matched', 'extra', 'missed'))
    for level in LEVELS:
        writer.writerows(trials(level))
