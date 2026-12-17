# عکس‌گو · Image Captioning

Generate a short English caption for a photograph on a CPU. The Persian right-to-left interface supports file selection, drag and drop, editable text, copying and UTF-8 downloads. The initial example runs through the same model as an uploaded photo.

## Run locally

Use Python 3.11. From this folder on a fresh installation run

```shell
python -m pip install -r requirements.txt
python download_model.py
python app.py
```

The initial download is about 245 MB. On Windows, double-click **Start.cmd** after setup. Open http://127.0.0.1:8543/ if the browser does not open automatically. Close the server window or press Ctrl+C to stop.

## Use

Choose **انتخاب عکس** or drop a JPG, PNG, BMP or WebP file on the preview. Captioning starts automatically. The maximum file size is 10 MiB and the maximum image area is 25 megapixels. Edit the caption and use **کپی متن** or **ذخیرهٔ متن** before changing pictures. **تولید توضیح** regenerates the caption and replaces edits.

## How it works

The app applies EXIF orientation, composites transparency over white, resizes the image to 224 × 224 and normalizes RGB channels to [-1, 1]. A Vision Transformer encodes the image. GPT-2 predicts tokens using greedy decoding with a repeated trigram constraint and a 30-token limit. The model is pretrained. No training or fine-tuning was performed here.

Images are processed in memory by a loopback-only server. Once the model and Python packages are present, captioning works offline. The same image normally yields the same caption. Captions can misidentify activities, objects and counts. Review them before use. This app is intended for everyday photographs and does not perform OCR or identify individuals.

## Credits

- [Original ViT-GPT2 model by nlpconnect](https://huggingface.co/nlpconnect/vit-gpt2-image-captioning)
- [Quantized ONNX conversion and vocabulary by Xenova](https://huggingface.co/Xenova/vit-gpt2-image-captioning/tree/077550ae0729f9af280c9d885ea9b0380fc8e815)
- [Sample dog photograph from PyTorch Hub](https://github.com/pytorch/hub/blob/master/images/dog.jpg)

