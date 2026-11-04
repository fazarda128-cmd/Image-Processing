import cv2
import numpy as np
import matplotlib.pyplot as plt

def generate_checkerboard():
    """Generates a synthetic grid image for corner detection testing."""
    grid = np.zeros((300, 300), dtype=np.uint8)
    square_size = 50
    for i in range(0, 300, square_size):
        for j in range(0, 300, square_size):
            if (i // square_size + j // square_size) % 2 == 0:
                grid[i:i+square_size, j:j+square_size] = 255
    return cv2.cvtColor(grid, cv2.COLOR_GRAY2BGR)

def detect_corners():
    # Try loading local image, fallback to synthetic checkerboard
    img = cv2.imread('images/chessboard.jpg')
    if img is None:
        print("Local image not found. Using generated grid pattern instead.")
        img = generate_checkerboard()

    # Convert to grayscale ($I = 0.299R + 0.587G + 0.114B$)[cite: 2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray_float = np.float32(gray)

    # Harris Corner Detector algorithm (k=0.04)[cite: 2]
    harris_response = cv2.cornerHarris(gray_float, blockSize=2, ksize=3, k=0.04)
    harris_response = cv2.dilate(harris_response, None)

    # Thresholding and marking corner points in red[cite: 2]
    result_img = img.copy()
    threshold = 0.01 * harris_response.max()
    result_img[harris_response > threshold] = [0, 0, 255] # Red overlay in BGR

    # Display and export visual results[cite: 2]
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result_rgb = cv2.cvtColor(result_img, cv2.COLOR_BGR2RGB)

    plt.figure(figsize=(10, 5))
    
    plt.subplot(1, 2, 1)
    plt.imshow(img_rgb)
    plt.title("Original Image")
    plt.axis("off")

    plt.subplot(1, 2, 2)
    plt.imshow(result_rgb)
    plt.title("Detected Corners (Harris)")
    plt.axis("off")

    plt.tight_layout()
    plt.savefig("outputs/corner_output.png")
    print("Output saved to outputs/corner_output.png")
    plt.show()

if __name__ == "__main__":
    detect_corners()