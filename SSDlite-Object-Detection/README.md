# SSDlite Object Detection

A local object detection app with a Persian right-to-left interface. Upload a photo to see bounding boxes, class labels and model confidence scores. Adjust the confidence threshold and export the annotated image as PNG.

## Run

Use Python 3.11 with a matching CPU build of PyTorch and Torchvision. On Windows, install the dependencies from the project folder.

```shell
python -m pip install torch==2.14.0 torchvision==0.29.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install Pillow
python download_model.py
python app.py
```

Open http://127.0.0.1:8545/ in a browser. On this computer, double-click **Start.cmd**. It uses the project-local Torchvision installation in `deps` and the installed Python environment. Stop the server with Ctrl+C.

## Use

Select a JPG, PNG, BMP or WebP image, or drop it onto the preview. The maximum size is 10 MiB and 25 megapixels. The app processes the image locally. Use the confidence slider to filter detections. Hover over a result to highlight its box. Save the annotated image using the image export button.

## Model

The app uses Torchvision's pretrained SSDlite 320 MobileNet V3 Large COCO weights. The model predicts objects from its trained categories. Scores are model confidence values and can be wrong. Some less common class names are displayed in English. The model was not trained or fine-tuned for this project.

The weights and dependencies are excluded from Git. The download script retrieves the official weights and checks the SHA-256 prefix. After setup, inference works offline.

## Sources

- [Torchvision SSDlite documentation](https://docs.pytorch.org/vision/stable/models/ssdlite.html)
- [Sample photograph from PyTorch Hub](https://github.com/pytorch/hub/blob/master/images/dog.jpg)
