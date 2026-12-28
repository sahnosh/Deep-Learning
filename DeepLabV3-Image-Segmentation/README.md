# DeepLabV3 Image Segmentation

A local semantic segmentation application with a Persian right-to-left interface. Upload an image to see color-coded regions, inspect class coverage, and export the current view as PNG.

## Setup

Use Python 3.11. Install matching CPU builds of PyTorch and Torchvision, then install the remaining dependencies.

```shell
python -m pip install torch==2.14.0 torchvision==0.29.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install Pillow numpy
python download_model.py
python app.py
```

On this computer, double-click **Start.cmd**. Open http://127.0.0.1:8546/ if the browser does not open automatically. Press Ctrl+C in the server window to stop. The launcher uses the project-local Torchvision in `deps` if present.

## Using the app

Choose an image or drop a JPG, PNG, BMP or WebP file onto the preview. The maximum input is 10 MiB and 25 megapixels. Switch between the original image, a color overlay and the transparent-background mask. Adjust overlay opacity and toggle classes in the list. Save the current view as a PNG.

The displayed percentage is the fraction of processed pixels assigned to a class. Exported images have a maximum side length of 768 pixels. The mask contains transparent pixels for the background and hidden classes.

## Model and limitations

The app uses pretrained DeepLabV3 with MobileNetV3 Large weights from Torchvision. The weights use 20 Pascal VOC categories plus background. Each pixel receives one class, so adjacent objects of the same class share a color. Predictions can miss objects or produce inaccurate boundaries. Images are processed locally in memory. After setup, the app works offline.

The download script verifies the official weight file by its SHA-256 prefix. Model files and dependencies are excluded from Git.

## Tests

After setup, run `python -B test_app.py` to check the sample and invalid input handling.

## Sources

- [Torchvision DeepLabV3 documentation](https://docs.pytorch.org/vision/stable/models/deeplabv3.html)
- [Sample photo from PyTorch Hub](https://github.com/pytorch/hub/blob/master/images/dog.jpg)
