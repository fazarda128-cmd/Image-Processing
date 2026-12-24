# Spatial filters and Harris corner detection

How does sharpening change which corners a detector keeps? Try the same threshold on an original image and its sharpened version.

[Five-slide presentation](Presentation.pdf) · [Project report](Report.md)

## Project contribution

**Does a mean filter before sharpening prevent false corners?** Slide 5 shows 19 detections for eight corners. The [noise experiment](noise_study.py) checks **where** the points land. OpenCV supplies the Harris detector. This project compares four processing choices on identical inputs, matches detections to known positions and measures the trade-off between extra and missed corners.

Open **Start.cmd → Noise test** or choose **Live demo → Noise test** on slide 5. Keep σ at 12 and switch the seed from 376 to 377.

| Noise sample | Sharpen only | 3 × 3 mean then sharpen |
|---|---|---|
| 376 (slide 5) | 8 matched, 11 extra | 8 matched, 0 extra |
| 377 | 8 matched, 10 extra | 7 matched, 0 extra |

With the second sample, smoothing removes the extra detections but loses one real corner. The table in the app averages 20 samples at the selected noise level. [Experimental design and results](Report.md#paired-noise-experiment) · [All 320 measurements](noise_results.csv) · [Matching tests](test_noise.py)

![Harris detections on the eight glass panes of De Bazel](demo.png)

Photo by Slaunger, with Harris markers. [Photo sources and CC BY-SA 4.0 credits](PhotoSources.md).

## Live presentation

On Windows, install Python 3.12 and extract the project first. Double-click **Start.cmd** while online for the first run. It creates a local virtual environment, installs missing dependencies, runs the tests and opens the app. Leave the terminal open. Subsequent launches work offline with dependencies in place.

Choose **Open slides**, then use F11 and the arrow keys. Press **Space** on slides 2, 3 and 4 to toggle the pixel calculation, checkerboard result and explanation of the 6.25% response. The arrow keys always change slides. On slide 5, **Live demo** opens the working UI. The three shortcuts load the same two squares, first at 1%, then at 10%, then sharpened at 10%. Each shortcut resets any uploaded photo. The server computes each result on demand. Select **Original** under Harris input to reverse the last change.

To repeat the noise test, choose **Save noisy input** on slide 5. Open **Live demo**, choose **Sharpened · 10%**, then load the downloaded PNG with **Local photo**. The noisy input produces 19 groups instead of 8.

The standalone HTML and PDF show precomputed results and work without Python. The live demo link appears only when the local server serves the slides.

## Real photographs

After the two-square experiment, open **Real photos**. Choose **Windows**, **Blackboard** or **Keypad**. Each opens at 20% with the masked detections superimposed on the photograph.

1. Choose **Original** to point out the target.
2. Choose **Grayscale Harris** to see responses on other textures. On the blackboard, try 1% to see chalk details and then reset to 20%.
3. Choose **Mask** to see the regions selected by color or intensity. Choose **Mask + Harris** to see the peaks on the photo.
4. Use **Enlarge** for a projector. Press Esc to return. **Save PNG** exports the current view and **Points CSV** lists every detection in source-image coordinates.

| Scene | Target at 20% | Reference check |
| --- | --- | --- |
| Windows | 4 windows with 2 panes each | 32 of 32 pane corners |
| Blackboard | Inner boundary of the writing surface | 4 of 4 corners |
| Keypad | 18 keys | 72 of 72 corners |

These checks use the three bundled photographs with scene-specific masks and a 12-pixel tolerance. See [method and limitations](Report.md#photographs-and-preprocessing). [photo_lab.py](photo_lab.py) computes the detections. Only [test_photos.py](test_photos.py) contains reference coordinates. The filter lab still accepts ordinary local uploads.

## Run locally

Use Python 3.12. Open a terminal in the project folder. On Windows, run these commands without activating the virtual environment.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe lab.py
```

On macOS or Linux use the following commands.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python lab.py
```

The local server opens a browser. If the browser stays closed, open the address printed in the terminal. Keep the terminal open during the demo and press Ctrl+C to stop. The three synthetic examples, bundled photos and all image processing work offline after installation. Photos stay on this computer. The tool accepts JPEG and PNG up to 10 MB and 24 megapixels and processes a preview up to 900 pixels per side.

## Reproduce the experiment

1. Start with **Grid**. Check the 25 red dots against the five rows and five columns of intersections.
2. Choose **Contrast**. With **Original** at 1%, both squares have four dots. Change the threshold to 10%. Only the brighter square retains its dots.
3. Keep 10% and choose **Sharpened** as the Harris input at strength 1. All eight dots return. Set strength to 0 to recover the original result.
4. Choose **Letters** to try larger mean windows. Select **Mean** as Harris input to see the effect on detections. Save any view as PNG.

## Files and verification

- [processing.py](processing.py) implements the spatial kernels. [corner_detection.py](corner_detection.py) computes and groups Harris peaks. Running either script still creates a figure in outputs. Optional files images/flower.jpg and images/chessboard.jpg replace the generated examples for those scripts.
- [lab.py](lab.py) handles examples, image decoding and the local HTTP interface. [lab.html](lab.html) contains controls, previews and downloads.
- Run `python -m unittest -v` with the environment's Python to check the grid coordinates, flat input, contrast thresholds, filter arithmetic and invalid input.
- Open [Presentation.html](Presentation.html) locally and use the arrow keys. Edit [presentation.template](presentation.template) and run `python build_demo.py` to refresh the HTML from the algorithms. Print to PDF in Chrome with backgrounds enabled and headers disabled. Verify the example measurements in the text if you change the algorithms.
