import cv2
import numpy as np
import matplotlib.pyplot as plt

def generate_sample_image():
    """Generates a synthetic color image for testing filters."""
    img = np.zeros((300, 300, 3), dtype=np.uint8)
    # Add colored shapes and patterns
    cv2.rectangle(img, (40, 40), (260, 260), (200, 200, 200), -1)
    cv2.circle(img, (150, 150), 60, (50, 100, 220), -1)
    cv2.putText(img, 'IP LAB', (85, 160), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
    return img

def apply_image_processing():
    # Try loading local image, fallback to generated image if not found
    img = cv2.imread('images/flower.jpg')
    if img is None:
        print("Local image not found. Using generated sample image instead.")
        img_rgb = generate_sample_image()
    else:
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # 1. Spatial Blurring (3x3 Mean Filter)[cite: 1]
    blur_kernel = np.ones((3, 3), np.float32) / 9.0
    blurred_img = cv2.filter2D(img_rgb, -1, blur_kernel)

    # 2. Spatial Sharpening Kernel[cite: 1]
    sharp_kernel = np.array([[ 0, -1,  0],
                             [-1,  5, -1],
                             [ 0, -1,  0]], dtype=np.float32)
    sharpened_img = cv2.filter2D(img_rgb, -1, sharp_kernel)

    # 3. Plotting results[cite: 1]
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 3, 1)
    plt.imshow(img_rgb)
    plt.title("Original Image")
    plt.axis("off")

    plt.subplot(1, 3, 2)
    plt.imshow(blurred_img)
    plt.title("Blurred (3x3 Mean)")
    plt.axis("off")

    plt.subplot(1, 3, 3)
    plt.imshow(sharpened_img)
    plt.title("Sharpened")
    plt.axis("off")

    plt.tight_layout()
    plt.savefig("outputs/blur_sharp_output.png")
    print("Output saved to outputs/blur_sharp_output.png")
    plt.show()

if __name__ == "__main__":
    apply_image_processing()