# CNN-Persian-Handwritten-Digits

A small convolutional neural network (CNN) reads one handwritten Persian digit **۰–۹** from an image. The Streamlit app has a right-to-left Persian interface and runs locally.

## Example · Persian digit ۵

The handwritten **۵** (five) below comes from the Hoda test set. The app isolates the ink, centers it on a 22 × 22 grid and predicts **۵**.

![A handwritten Persian ۵, its processed CNN input and the predicted digit ۵](preview.png)

Try the [sample image](example_5.png) in the app or run the first cell of the [notebook](CNN_Handwritten_Digits.ipynb) to reproduce the prediction.

## Run the app

From this directory, use Python 3.11 and run the following commands. Both trained models are included.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows, you can also double-click [Start.cmd](Start.cmd) after installing the dependencies.

1. Click **انتخاب عکس** (Choose image), drop a photo into the upload area or select a built-in example.
2. Compare the original image with the processed input. If the crop includes shadows or extra marks, try a closer photo.
3. Review the three highest model scores. Click **پاک کردن** (Clear) to start over.

Use dark ink on plain white paper. The app accepts PNG, JPEG, WebP and BMP images up to 10 MB. It processes images on your computer without saving uploads to the project folder. It supports single digits only.

## Persian model results

The [Persian CNN](persian.py) trained on 60,000 Hoda examples for five epochs. It correctly classified **19,684 of 20,000 test images (98.42%)**. This accuracy measures performance on the Hoda test set. Lighting, camera angle and handwriting can affect results on personal photos. A model score describes one prediction and does not measure test accuracy.

Run `python train_persian.py` to download the [Hoda data](https://github.com/amir-saniyan/HodaDatasetReader) if needed, retrain the classifier and replace [persian.pt](persian.pt) and [persian_metrics.json](persian_metrics.json). The sample above is the first digit labeled 5 in the Hoda test file, displayed with dark ink and a white margin.

## Separate UCI experiment

The second part of the notebook explores an independent model trained on 3,823 images of Western digits. It classified 1,724 of 1,797 test images correctly (95.94%). Open [Explore.html](Explore.html) locally to filter these predictions by digit or inspect mistakes.

To reproduce this experiment with a Python 3 Jupyter kernel, run the following commands in order.

```bash
python digits.py
python report.py
python build.py
```

The first command replaces the UCI model and metrics. The second rebuilds the UCI explorer and the Persian preview using their respective checkpoints. The last executes and saves the notebook.
