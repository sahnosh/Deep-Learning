# واژه‌خوان · Persian handwritten word reader

Write a single Persian word with a mouse or stylus, or choose a tightly cropped photo. The local right-to-left interface lets you adjust pen width, undo strokes, review alternate readings, edit the result and copy it. The program accepts PNG, JPEG, BMP and WebP files up to 10 MB. User images are processed in memory.

## Run on Windows

Double-click **Start.cmd**. To run from another Python 3.11 environment, install the dependencies and start the local server from this directory.

```sh
python -m pip install -r requirements.txt
python app.py
```

The app listens only at http://127.0.0.1:8541 and requires the files in `data/`. No internet connection is required for inference.

## Model

This project uses the pretrained [Bina 0.2 RizehPizeh model](https://huggingface.co/Reza2kn/Bina-0.2-RizehPizeh/tree/993527413ff74ef6d446df91c715a4e0825abe5b) by Reza2kn, based on PaddleOCR PP-OCRv6. The original graph, parameters, character dictionary, [provenance](data/MODEL_PROVENANCE.json) and [Apache 2.0 license](data/LICENSE) are included. No weights were trained here.

[graph.py](graph.py) evaluates this specific inference graph with PyTorch on CPU. [recognizer.py](recognizer.py) crops the foreground and uses multiple horizontal arrangements of the word to suit a line recognizer. It decodes CTC predictions in Persian reading order and combines readings by agreement and character scores. There is no fixed vocabulary. Scores are uncalibrated. Treat suggestions as editable drafts.

## Development checks

Run `python test_words.py` with the supplied environment. This uses three public [POH-Db](https://github.com/SLTLabAUT/POH-Db) word groups (100, 10028 and 10030) with manually separated stroke ranges. It requests the original InkML files if missing. The ten printed examples use Windows Tahoma. These cases informed development and do not provide an independent accuracy estimate.

| Inputs | First suggestion correct | Correct within three |
| --- | ---: | ---: |
| Handwriting | 12/20 | 16/20 |
| Printed | 10/10 | 10/10 |

Comparison ignores a final period and zero-width non-joiners. For example, the model read بشقاب and کشف correctly but misread شیشه. The reader is designed for one horizontal word. It can miss dots and confuse similar letters. Avoid multi-line documents, noisy backgrounds and numbers.
