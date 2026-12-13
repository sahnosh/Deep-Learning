# Qalam | Persian handwritten letter recognition

Draw one Persian letter or upload a cropped image. The local right-to-left interface shows the three highest scores and the 28 × 28 input seen by a small PyTorch CNN. The app supports the 32 Persian letters plus **آ** as a separate class. It does not transcribe words or numbers.

## Run locally

Double-click **Start.cmd** on this Windows computer. For a new Python 3.11 environment, run these commands from the project folder.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address=127.0.0.1
```

The saved checkpoint runs offline. Use **نوشتن با قلم** to draw, **برگشت** to undo the last stroke and **تشخیص حرف** to classify. Under **انتخاب عکس**, select or drop a PNG, JPEG, BMP or WebP up to 10 MB. Keep all dots visible. Use dark ink on plain paper and crop away unrelated marks. Images are processed in memory.

## Evaluation

The [notebook](CNN_Persian_Letters.ipynb) explains training and evaluates the saved classifier. Run it locally to render the handwriting samples. The published notebook retains the scores and learning curves.

The selected model correctly identified **224 of 244 handwritten test images (91.80%)**. This is a small exploratory experiment using the first 33 complete writer IDs in MPHD. It is not an official benchmark. Scores on a drawing pad or phone photos may differ substantially. Similar letters can be confused when dots touch or disappear. The classifier always picks a letter for an accepted image.

| Split | Writers | Handwritten images | Printed examples |
| --- | ---: | ---: | ---: |
| Training | 25 | 1,525 | 462 |
| Validation | 4 | 244 | 0 |
| Test | 4 | 244 | 0 |

[Training](train.py) groups positional forms by base letter and excludes initial yeh with hamza. Writers are shuffled with seed 42 before splitting. Printed samples use 14 available Windows fonts. The training loop applies random affine transforms and optimizes cross-entropy with AdamW for 30 epochs. Epoch 26 had the lowest validation loss. [Results](metrics.json) include the confusion matrix in the class order defined in [letters.py](letters.py).

Run `python verify.py` to check the saved checkpoint, confusion matrix, PNG processing and blank input rejection. Run `python train.py` to replace the checkpoint and results. Font availability can change the training set. If the local cache is absent, [fetch.py](fetch.py) requests the first part of the data archive and retains only the 2,013 relevant character files.

## Data and scope

[MPHD on Zenodo](https://doi.org/10.5281/zenodo.22659290) · [Dataset documentation and character mapping](https://github.com/jampour/MPHD) · [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). This local project is for noncommercial study. The cache and processed handwriting samples are excluded from Git. The [dataset license](https://github.com/jampour/MPHD/blob/main/LICENSE) applies to MPHD.

Mahdi Jampour et al. (2026). *MPHD: A Multi-Purpose Persian Handwriting Dataset and Diagnostic Benchmark for Visual Understanding*. Submitted for publication.
