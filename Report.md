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

The presentation builder adds one Gaussian noise sample per pixel to all three channels before sharpening (mean 0, standard deviation 12 intensity levels, NumPy default_rng seed 376). It rounds and clips to 8-bit values. With sharpening strength 1 and a 10% threshold, the clean input produced 8 groups and the noisy input produced 19. Counting groups alone cannot show whether Harris found all eight corners. The next experiment checks their locations.

## Paired noise experiment

The project extends the single example on slide 5 by testing a processing sequence and measuring its errors. OpenCV computes the Harris response throughout. The question is whether a 3 × 3 mean filter can suppress noise before sharpening without erasing weak corners.

For each noise standard deviation (0, 6, 12, 18), the [experiment](noise_study.py) uses seeds 376 through 395. Each seed supplies the **same image to all four methods**. The zero-noise inputs are identical controls. The combined method sharpens the output of the mean filter. Sharpening strength stays at 1 and the relative threshold stays at 10% of each processed image’s peak.

The reference points are the centers of the corner pixels of the two filled squares, at x = 25, 134, 165, 274 and y = 95, 204. After detection, the nearest point within five pixels of each reference earns one match. The search circles do not overlap. Additional points count as extras, including duplicate detections. A reference with no match counts as missed. This tolerance allows small shifts caused by filtering and grouping.

**Average counts per image at σ = 12**

| Input | Matched out of 8 | Extra | Missed |
|---|---:|---:|---:|
| Original | 4.20 | 0.00 | 3.80 |
| Mean only | 4.10 | 0.00 | 3.90 |
| Sharpen only | 7.85 | 12.55 | 0.15 |
| Mean then sharpen | 7.80 | 0.00 | 0.20 |

At seed 376, all eight corners survived both sharpening methods. Smoothing first removed the 11 extra detections. Seed 377 illustrates the cost. Sharpening alone found all eight with ten extras. Smoothing first found seven with no extras. Across the 20 trials, the combined method missed four corners out of 160 compared with three for sharpening alone.

At σ = 18, the combined method still produced an average of 0.25 extras per image. All observations use the same two squares. A change in scene geometry, matching radius or relative threshold could change the comparison. These measurements cannot establish performance on real photographs.

To reproduce the [CSV](noise_results.csv), run `python noise_study.py > repeat.csv` from a terminal in the project folder. The recorded run used OpenCV 5.1.0 and NumPy 2.3.5. The app recalculates the measurements locally. [Tests](test_noise.py) cover duplicates, the tolerance boundary, the clean control and the noisy example.

## Photographs and preprocessing

A second experiment asks which corners belong to a particular structure in a photograph. The [three source photographs](PhotoSources.md) show a stone facade, a school blackboard and a numeric keypad. On the facade, the stone ornaments produce strong responses alongside the glass. On the keypad, the printed symbols compete with the key outlines.

### Method

The photo lab compares the grayscale image with a binary mask. Each scene uses a simple rule chosen for that image. For the glass, blue must exceed red by more than 35 intensity levels. For the writing surface, grayscale intensity must be below 98. For the dark gaps around the keys it must be below 30.

A 5 × 5 morphological closing bridges small gaps. The program fills external contours larger than 3,500 square pixels and rejects contours touching the image border. Filling a key outline suppresses its printed symbol. Filling the writing surface suppresses the chalk. The mask retains the measured outline of each region.

The photo experiment uses a larger neighborhood than the 300 × 300 synthetic examples. Both the grayscale image and the mask receive Gaussian smoothing with σ = 2.5 pixels. Harris uses an 11 × 11 block, a 3 × 3 derivative aperture and k = 0.04. The program keeps local maxima in a 15 × 15 neighborhood above 20% of each input's own peak and combines connected peak pixels. Every retained point appears on the photo. The detector never receives reference locations or a requested number of corners.

### Measured results

| Target | Grayscale peaks | Mask peaks | Reference corners matched |
| --- | ---: | ---: | ---: |
| 8 blue panes in 4 windows | 203 | 32 | 32 of 32 |
| 1 inner writing surface | 10 | 4 | 4 of 4 |
| 18 keys including the wide zero and tall Enter | 31 | 72 | 72 of 72 |

The [location tests](test_photos.py) compare each masked result to approximate corners marked by hand in source pixels. The test requires one distinct detection per reference, a Euclidean distance of at most 12 pixels and no extra detections. This tolerance allows for rounded keys and for Harris maxima just inside an edge. A translation test checks that the detections move when the board moves.

At 50%, the masked keypad drops from 72 detections to 62. At 1%, the unmasked blackboard produces 129 responses, including details of the writing. These are local changes in brightness. The detector does not read text or recognize an object category.

The color and intensity rules were chosen and evaluated on the same three photographs. These results demonstrate the effect of preprocessing on those examples only. Different lighting, material, scale or color can cause a mask to miss or merge objects. A broader evaluation would require separate labeled photographs and fixed rules.

## Limitations and conclusion

Sharpening helped recover the dim square in this controlled experiment. It can also amplify noise or introduce halos. Grouping can merge distinct nearby corners, and a centroid may fall between peak pixels. On the photographed scenes, isolating the target before Harris reduced responses on unrelated textures and exposed more key corners. The target definition determines which detections count as useful.

## References

- C. Harris and M. Stephens (1988). [A Combined Corner and Edge Detector](https://doi.org/10.5244/C.2.23). Alvey Vision Conference, 147–151.
- OpenCV documentation on [feature detection](https://docs.opencv.org/4.x/dd/d1a/group__imgproc__feature.html) and [image filtering](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html).
- [Original project](https://github.com/fazarda128-cmd/Image-Processing/tree/27c84ad), including the checkerboard and lettering examples.
