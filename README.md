# Spatial filters and Harris corner detection

How does sharpening change which corners a detector keeps? Try the same threshold on an original image and its sharpened version.

[Five-slide presentation](Presentation.pdf) · [Project report](Report.md)

![Local demo showing 25 grid intersections](demo.png)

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

The local server opens a browser. If the browser stays closed, open the address printed in the terminal. Keep the terminal open during the demo and press Ctrl+C to stop. The three examples and all image processing work offline after installation. Photos stay on this computer. The tool accepts JPEG and PNG up to 10 MB and 24 megapixels and processes a preview up to 900 pixels per side.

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
