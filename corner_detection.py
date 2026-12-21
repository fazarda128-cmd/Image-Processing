"""Harris responses and one representative per cluster of nearby peaks."""
import cv2
import numpy as np
from processing import local_image, plot


def generate_checkerboard():
    y, x = np.indices((300, 300))
    grid = np.uint8((x//50 + y//50) % 2 == 0) * 255
    return cv2.cvtColor(grid, cv2.COLOR_GRAY2RGB)


def corners(rgb, percent=1):
    if not 0 < percent <= 100:
        raise ValueError("Threshold must be in (0, 100]")
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    r = cv2.cornerHarris(gray.astype(np.float32), blockSize=2, ksize=3, k=0.04)
    # Compare the original response to a local maximum. Do not count
    # every pixel of the expanded response as a separate corner.
    peaks = (r > max(0, r.max()) * (percent / 100)) & (r == cv2.dilate(r, None))
    # Expand the peak mask by one pixel to merge nearby responses.
    clusters = cv2.dilate(peaks.astype('uint8'), None)
    _, _, _, centers = cv2.connectedComponentsWithStats(clusters, connectivity=8)
    points = np.rint(centers[1:]).astype(int)
    marked = rgb.copy()
    for x, y in points:
        cv2.circle(marked, (int(x), int(y)), 4, (255, 48, 58), -1, cv2.LINE_AA)
    return marked, points


def detect_corners():
    rgb = local_image('chessboard.jpg', generate_checkerboard)
    marked, points = corners(rgb)
    plot([('Original', rgb), (f'Harris ({len(points)} peaks)', marked)], 'corner_output.png')


if __name__ == '__main__':
    detect_corners()
