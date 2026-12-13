# Handwritten digits with a small CNN

## Persian digit upload

From this folder, install the dependencies once with `python -m pip install -r requirements.txt` (Python 3.11). Both trained models are included. No dataset download or retraining is needed to run the app.

On Windows double-click Start.cmd or run `python -m streamlit run app.py`. Choose a tightly cropped photo of one Persian handwritten digit on plain paper. The app runs locally, corrects orientation, thresholds the image and centers the ink on a 22 × 22 canvas. It cannot transcribe text or multi-digit numbers.

The separate persian.pt CNN trained on 60,000 Hoda digits for five epochs and classified 19,684 of 20,000 test digits correctly (98.42%). This score measures clean test digits, not phone photos. Run `python train_persian.py` to download the data, retrain the model and generate local examples in `data/digit_*.png`. Data and CDB format reference: [Hoda dataset reader](https://github.com/amir-saniyan/HodaDatasetReader).

## Original UCI model

Open **Explore.html** offline to filter the saved predictions by digit or correctness. The [notebook](CNN_Handwritten_Digits.ipynb) shows the architecture, loss curve, confusion matrix and five errors.

![First ten test examples](preview.png)

The two-convolution PyTorch model classified **1,724 of 1,797** held-out images correctly (95.94%). It uses the official split with 3,823 training examples. The result applies to normalized 8 × 8 digit images. Camera photos and other handwriting styles may behave differently.

## Reproduce with Python 3.11

Run from this folder in an environment with a Python 3 Jupyter kernel:

```
python -m pip install -r requirements.txt
python digits.py
python report.py
python build.py
```

The first command after installation trains for 15 epochs and replaces digits.pt and metrics.json. The next two regenerate the offline explorer, preview and executed notebook. The dataset downloads automatically if missing.

## Data credit

E. Alpaydin and C. Kaynak, [Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Images are scaled and displayed alongside model predictions.
