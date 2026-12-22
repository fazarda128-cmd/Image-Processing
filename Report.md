# How spatial filters affect Harris corner detection

Arda Tacar | CENG376 Image Processing

## Research question

Can sharpening make weak corners pass a fixed relative threshold? This experiment holds square size and location constant while changing contrast. A checkerboard provides a separate check of localization, and a lettering sample shows how the filters change edges.

## Data and procedure

The examples use 300 × 300 RGB arrays. Grid alternates black and white cells every 50 pixels. Its internal intersections lie at all combinations of x and y in {50, 100, 150, 200, 250}. Contrast places two 110 × 110 squares at intensities 230 and 130 on a background of 30. Their intensity steps are 200 and 100. Letters uses the original IP LAB pattern.

The program applies each filter independently to the original RGB array with reflected borders. The mean kernel gives each of the n² pixels a weight of 1/n². At the left edge of the dim square, pixel (165, 150) changes from 130 to round((30 + 130 + 130)/3) = 97 for a 3 × 3 mean. The sharpening kernel multiplies the center by 1 + 4a and subtracts a times the sum of the four direct neighbors. For a = 1 the same pixel becomes 230. OpenCV clips results to the 8-bit range. Flat areas retain their intensity because each kernel sums to one.

## Corner scoring and grouping

The detector converts the selected RGB result to grayscale and then float32. OpenCV uses 3 × 3 Sobel derivatives and a 2 × 2 neighborhood for the gradient matrix M. Harris assigns the score R = det(M) − 0.04 trace(M)². A single strong gradient direction suggests an edge. Strong changes in both directions can yield a positive corner score.

The threshold is a percentage of the current image's maximum response. A candidate must be positive, strictly exceed the threshold and equal its 3 × 3 local maximum. Dilation expands this binary peak mask by one pixel. The program draws a dot at the rounded centroid of each 8-connected group. Dilation here groups nearby peaks after thresholding. Counting all pixels in a dilated response would inflate the count.

## Results

| Input | Relative threshold | Groups on left | Groups on right | Total |
|---|---:|---:|---:|---:|
| Original squares | 1% | 4 | 4 | 8 |
| Original squares | 10% | 4 | 0 | 4 |
| Mean, 3 × 3 | 10% | 4 | 0 | 4 |
| Sharpened, a = 1 | 10% | 4 | 4 | 8 |

The weaker step is half as large. Before clipping, scaling the gradient by one half scales the entries of M by one quarter and the Harris score by one sixteenth. The measured right-to-left peak ratio is 6.25%. This explains the loss at 10%. After sharpening, clipping affects the two edges differently. The measured ratio rises to 36.02% and both squares pass. The detector recomputes the absolute cutoff for each input.

On Grid at 1%, the local maximum test alone produced 100 peak pixels. Grouping yielded 25 centers, all matching the expected coordinates with no extra centers. A constant image yielded zero. The [automated checks](test_lab.py) use exact grid coordinates and check the number and side of the retained square corners.

## Noise check

The dim square reached 6.41% of the maximum response after mean filtering, below the 10% cutoff. After sharpening the clean image it reached 36.02%. To check whether more detections always indicate better performance, the program repeats the sharpening experiment on a noisy copy of the same squares.

The presentation builder adds one Gaussian noise sample per pixel to all three channels before sharpening (mean 0, standard deviation 12 intensity levels, NumPy default_rng seed 376). It rounds and clips to 8-bit values. With sharpening strength 1 and a 10% threshold, the clean input produced 8 groups and the noisy input produced 19. With only eight true corners, at least 11 groups cannot be unique correct matches. The result describes one fixed noise realization. Estimating average error would require repeated trials.

## Limitations and conclusion

Sharpening helped recover the dim square in this controlled experiment. It can also amplify noise or introduce halos. Grouping can merge distinct nearby corners, and a centroid may fall between peak pixels. These synthetic results do not establish performance on photographs. A follow-up study could annotate real scenes and compare precision and recall within a fixed pixel tolerance across noise levels.

## References

- C. Harris and M. Stephens (1988). [A Combined Corner and Edge Detector](https://doi.org/10.5244/C.2.23). Alvey Vision Conference, 147–151.
- OpenCV documentation on [feature detection](https://docs.opencv.org/4.x/dd/d1a/group__imgproc__feature.html) and [image filtering](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html).
- [Original project](https://github.com/fazarda128-cmd/Image-Processing/tree/27c84ad), including the checkerboard and lettering examples.
