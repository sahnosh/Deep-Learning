# Image Captioning with ViT and GPT-2

Generate a short English caption for a photograph on a CPU. The Persian right-to-left interface supports file selection, drag and drop, editable text, copying and UTF-8 downloads. The initial example runs through the same model as an uploaded photo.

## Run locally

Use Python 3.11. For the first run, open a terminal in the project folder and run the following commands.

```shell
python -m pip install -r requirements.txt
python download_model.py
python app.py
```

The initial download is about 245 MB. On Windows, double-click **Start.cmd** after setup. Open http://127.0.0.1:8543/ if the browser does not open automatically. Close the server window or press Ctrl+C to stop.

## How to use the app

The interface is in Persian. The instructions below use English translations of the button labels.

1. Click **Select Photo** (the upload icon) or drag a JPG, PNG, BMP or WebP file onto the preview. The app accepts images up to 10 MiB and 25 megapixels.
2. The app generates an English caption automatically. Review the text and edit it directly in the caption box.
3. Click **Copy Text** to copy the caption to the clipboard or **Save Text** to download it as a UTF-8 text file.

Save any edits before selecting another photo or clicking **Generate Caption** (the sparkle icon). Both actions replace the current text.

## How it works

The app applies EXIF orientation, composites transparency over white, resizes the image to 224 × 224 and normalizes RGB channels to [-1, 1]. A Vision Transformer encodes the image. GPT-2 predicts tokens using greedy decoding with a repeated trigram constraint and a 30-token limit. The model is pretrained. No training or fine-tuning was performed here.

Images are processed in memory by a loopback-only server. Once the model and Python packages are present, captioning works offline. The same image normally yields the same caption. Captions can misidentify activities, objects and counts. Review them before use. This app is intended for everyday photographs and does not perform OCR or identify individuals.

## Credits

- [Original ViT-GPT2 model by nlpconnect](https://huggingface.co/nlpconnect/vit-gpt2-image-captioning)
- [Quantized ONNX conversion and vocabulary by Xenova](https://huggingface.co/Xenova/vit-gpt2-image-captioning/tree/077550ae0729f9af280c9d885ea9b0380fc8e815)
- [Sample dog photograph from PyTorch Hub](https://github.com/pytorch/hub/blob/master/images/dog.jpg)
