"""Spatial filters, with RGB input and output."""
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent


def generate_sample_image():
    img = np.zeros((300, 300, 3), dtype=np.uint8)
    cv2.rectangle(img, (40, 40), (260, 260), (200, 200, 200), -1)
    cv2.circle(img, (150, 150), 60, (50, 100, 220), -1)
    cv2.putText(img, 'IP LAB', (85, 160), cv2.FONT_HERSHEY_SIMPLEX, 1.2,
                (255, 255, 255), 3)
    return img


def local_image(name, fallback):
    path = ROOT / 'images' / name
    bgr = cv2.imread(str(path)) if path.is_file() else None
    return fallback() if bgr is None else cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def filters(rgb, size=3, strength=1):
    """Apply both filters independently, using reflected borders."""
    if size not in (3, 5, 7, 9) or strength not in (0, 0.5, 1, 1.5, 2):
        raise ValueError("Unsupported filter setting")
    mean = np.ones((size, size), np.float32) / size**2
    a = strength
    sharp = np.array([[0, -a, 0], [-a, 1+4*a, -a], [0, -a, 0]], np.float32)
    return cv2.filter2D(rgb, -1, mean), cv2.filter2D(rgb, -1, sharp)


def plot(images, name):
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, len(images), figsize=(4*len(images), 4))
    for ax, (title, image) in zip(axes, images):
        ax.imshow(image)
        ax.set_title(title)
        ax.axis('off')
    fig.tight_layout()
    (ROOT / 'outputs').mkdir(exist_ok=True)
    fig.savefig(ROOT / 'outputs' / name)
    plt.show()


def apply_image_processing():
    rgb = local_image('flower.jpg', generate_sample_image)
    blur, sharp = filters(rgb)
    plot([('Original', rgb), ('Mean 3×3', blur), ('Sharpened', sharp)],
         'blur_sharp_output.png')


if __name__ == '__main__':
    apply_image_processing()
