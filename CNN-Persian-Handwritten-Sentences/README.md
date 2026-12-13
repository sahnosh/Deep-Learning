# جمله‌خوان · Persian handwritten sentence reader

Draw a short sentence or upload a tightly cropped image of horizontal Persian text. Review the editable transcription before copying it or exporting a UTF-8 text file. Images are processed in memory on the local computer. The printed demo uses browser-rendered text and the same OCR endpoint as the drawing pad.

## Run

On this computer double-click **Start.cmd**. The local page opens at http://127.0.0.1:8542. In another Python 3.11 environment, run these commands from the project folder.

```sh
python -m pip install -r requirements.txt
python app.py
```

Select **نوشتن با قلم** to write, or **انتخاب عکس** for a PNG, JPG, BMP or WebP file up to 10 MB and 25 megapixels. Keep each line horizontal. Use the line count menu if automatic separation fails. Manual mode assumes evenly spaced lines. Up to eight lines are supported. Clearing the input retains the previous transcription until you replace it.

## Model and processing

The pretrained [Bina 0.2 RizehPizeh](https://huggingface.co/Reza2kn/Bina-0.2-RizehPizeh/tree/993527413ff74ef6d446df91c715a4e0825abe5b) model by Reza2kn is based on PaddleOCR PP-OCRv6. This project uses a local PyTorch executor for the original inference graph. The weights were not retrained. See the [model license](data/LICENSE) and [provenance](data/MODEL_PROVENANCE.json).

The recognizer normalizes contrast, estimates baselines from horizontal ink density and reads each crop using CTC decoding. It restores Persian reading order, including number runs. For crowded lines it also tests splitting near whitespace and reading the two halves from right to left. Scores only help select readings and flag uncertain lines. Even confident results can be wrong.

## Development checks and limits

The local [evaluation script](evaluate.py) uses 16 complete line images from the first two writers in the first 2,048,000 bytes of the [MPHD archive](https://zenodo.org/records/22659290), stored locally in `temp/sample.part`. The archive fragment is excluded from Git. Run `python evaluate.py` to repeat the checks. This subset was used during development, not as an independent benchmark.

| Check | Result |
| --- | --- |
| Character edits without whitespace or ZWNJ | 347 / 1,098 (31.6% error rate) |
| Exact handwritten lines after normalization | 0 / 16 |
| Automatic and manual line counts on stacked examples | 2, 3 and 5 lines correctly separated |

Short, clear sentences are recommended. Dense writing, connected lines, punctuation, shadows and page margins may cause errors. The output is a draft.

Mahdi Jampour et al. (2026). *MPHD: A Multi-Purpose Persian Handwriting Dataset and Diagnostic Benchmark for Visual Understanding*. Submitted for publication. [MPHD dataset terms](https://github.com/jampour/MPHD/blob/main/LICENSE) · [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/).
