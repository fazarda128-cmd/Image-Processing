"""Harris on three photographed scenes, with an optional scene-specific mask."""
import cv2
import numpy as np
from processing import ROOT

SOURCES = {
    'windows': ('windows.jpg', 'Slaunger', 'Window_detail_De_Bazel_Vijzelstraat_Amsterdam_2016-09-13-6627.jpg'),
    'blackboard': ('blackboard.jpg', 'Mustafa MVC', 'Apl_museum_58.jpg'),
    'keypad': ('keypad.jpg', 'Karl432', 'Brazilian_computer_keyboard_(produced_2016)_-_numeric_keypad_(1).jpg'),
}


def read_photo(name):
    image = cv2.imdecode(np.frombuffer((ROOT / SOURCES[name][0]).read_bytes(),
                                       dtype=np.uint8), cv2.IMREAD_COLOR)
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def isolate(rgb, name):
    """Separate blue panes, a dark chalk surface or dark key outlines."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    if name == 'windows':
        foreground = cv2.subtract(rgb[:, :, 2], rgb[:, :, 0]) > 35
    elif name in ('blackboard', 'keypad'):
        foreground = gray < (98 if name == 'blackboard' else 30)
    else:
        raise ValueError('Unknown photo')
    binary = foreground.astype(np.uint8) * 255
    closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    height, width = gray.shape
    kept = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if x == 0 or y == 0 or x + w == width or y + h == height:
            continue
        if cv2.contourArea(contour) > 3500:
            kept.append(contour)
    mask = np.zeros_like(gray)
    cv2.drawContours(mask, kept, -1, 255, cv2.FILLED)
    return mask, len(kept)


def peaks(plane, percent):
    """Use the same scale, smoothing and local peak rule on both inputs."""
    if not 0 < percent <= 100:
        raise ValueError('Invalid response threshold')
    smooth = cv2.GaussianBlur(plane.astype(np.float32), (0, 0), 2.5)
    scores = cv2.cornerHarris(smooth, blockSize=11, ksize=3, k=0.04)
    peak = scores.max()
    if peak <= 0:
        return np.empty((0, 2), dtype=int)
    local = scores == cv2.dilate(scores, np.ones((15, 15), np.uint8))
    keep = local & (scores > peak * (percent / 100))
    centers = cv2.connectedComponentsWithStats(keep.astype('uint8'), connectivity=8)[3][1:]
    return np.rint(centers).astype(int)


def analyze(name, percent):
    rgb = read_photo(name)
    mask, regions = isolate(rgb, name)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    return dict(regions=regions, direct=peaks(gray, percent).tolist(),
                focused=peaks(mask, percent).tolist()), rgb, mask
