# BERT Tiny for English review sentiment

Classify short English reviews as positive or negative. The included PyTorch checkpoint runs locally on CPU. Try the Streamlit app or open the [executed notebook](BERT_Sentiment_Analysis.ipynb) to inspect tokenization, attention masks, training curves and predictions.

## Results

The selected checkpoint classified **260 of 299** held-out sentences correctly.

| Accuracy | Precision | Recall | F1 |
| --- | --- | --- | --- |
| 86.96% | 90.44% | 82.55% | 86.32% |

Precision, recall and F1 refer to the positive class. The model missed 26 positive reviews and labeled 13 negative reviews as positive. Training loss kept falling after epoch 3 while validation loss rose, so we kept epoch 3.

![Training and validation loss with the test confusion matrix](evaluation.png)

## Run locally

From this directory with Python 3.11:

```sh
python -m venv .venv
# Windows PowerShell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

On Windows you can also double-click **Start.cmd** after installation. On macOS or Linux use `.venv/bin/python` in both commands. The app reads the tokenizer and model from this directory and needs no API key or network connection for inference.

## Reproduce the experiment

Run `.venv\Scripts\python.exe train.py` or select the environment in Jupyter and set `RETRAIN = True` in the notebook. This replaces the local checkpoint and results. Run the notebook to regenerate the figure. First-time training downloads the data and base weights into `inputs/`.

- **Data** — [Sentiment Labelled Sentences](https://doi.org/10.24432/C57604), D. Kotzias, UCI Machine Learning Repository (2015), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Amazon, IMDb and Yelp contribute 1,000 sentences each. Ignoring case and whitespace differences removes 21 duplicates.
- **Split** — Seed 42, stratified by source and label. 2,381 train, 299 validation and 299 test sentences. The test set is reserved for final evaluation.
- **Model** — [prajjwal1/bert-tiny](https://huggingface.co/prajjwal1/bert-tiny), revision pinned in [prepare.py](prepare.py). Fine-tune all layers for five epochs using AdamW, learning rate 0.00015, batch size 32, maximum length 64 and gradient clipping at 1.0. Select by minimum validation loss. See [run metrics](results.json). Retraining can vary across platforms.

## Limits

The model has no neutral class. Long reviews are truncated to 62 text tokens. Mixed sentiment, sarcasm and unfamiliar domains may produce unreliable scores. This experiment measures performance on one split of short English reviews.
