"""Run the exported checkpoint without network access."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.environ.setdefault("HF_HOME", str(ROOT / "inputs" / "hf"))
import torch
from transformers import BertForSequenceClassification, BertTokenizerFast


def load_model():
    torch.set_num_threads(3)
    tokenizer = BertTokenizerFast.from_pretrained(ROOT, local_files_only=True)
    model = BertForSequenceClassification.from_pretrained(ROOT, local_files_only=True)
    return tokenizer, model.eval()


@torch.inference_mode()
def predict(text, tokenizer, model):
    if not text.strip():
        raise ValueError("Enter a review first.")
    inputs = tokenizer(text.strip(), truncation=True, max_length=64, return_tensors="pt")
    scores = model(**inputs).logits.softmax(dim=1)[0]
    return {model.config.id2label[i]: float(score) for i, score in enumerate(scores)}
