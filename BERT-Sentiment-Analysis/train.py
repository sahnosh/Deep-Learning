"""Fine-tune BERT Tiny on English sentence polarity."""
import json
import os
import random
from collections import defaultdict
from zipfile import ZipFile

from prepare import BASE, CACHE, ROOT, prepare

os.environ.setdefault("HF_HOME", str(CACHE / "hf"))
import torch
from transformers import BertForSequenceClassification, BertTokenizerFast

SEED = 42
LIMIT = 64


def split_reviews():
    groups = defaultdict(list)
    seen = set()
    with ZipFile(CACHE / "reviews.zip") as archive:
        for domain in ("amazon_cells", "imdb", "yelp"):
            data = archive.read(f"sentiment labelled sentences/{domain}_labelled.txt")
            for raw in data.splitlines():
                line = raw.decode("utf-8")
                text, label = line.rsplit("\t", 1)
                key = " ".join(text.casefold().split())
                if key not in seen:
                    groups[domain, int(label)].append((text, int(label)))
                    seen.add(key)
    rng = random.Random(SEED)
    train, val, test = [], [], []
    for rows in groups.values():
        rng.shuffle(rows)
        n = round(len(rows) / 10)
        train.extend(rows[2*n:])
        val.extend(rows[:n])
        test.extend(rows[n:2*n])
    return train, val, test


def batches(rows, tokenizer):
    for i in range(0, len(rows), 32):
        texts, labels = zip(*rows[i:i+32])
        x = tokenizer(list(texts), padding=True, truncation=True,
                      max_length=LIMIT, return_tensors="pt")
        yield x, torch.tensor(labels)


@torch.no_grad()
def evaluate(model, rows, tokenizer):
    model.eval()
    loss = 0.
    matrix = [[0, 0], [0, 0]]
    for x, y in batches(rows, tokenizer):
        out = model(**x, labels=y)
        loss += out.loss.item() * len(y)
        for a, p in zip(y.tolist(), out.logits.argmax(1).tolist()):
            matrix[a][p] += 1
    (tn, fp), (fn, tp) = matrix
    return dict(loss=loss/len(rows), accuracy=(tn+tp)/len(rows),
                precision=tp/max(tp+fp, 1), recall=tp/max(tp+fn, 1),
                f1=2*tp/max(2*tp+fp+fn, 1), matrix=matrix)


def main():
    prepare()
    torch.set_num_threads(3)
    torch.manual_seed(SEED)
    rng = random.Random(SEED)
    train, val, test = split_reviews()
    tok = BertTokenizerFast(vocab_file=str(BASE / "vocab.txt"))
    labels = {0: "Negative", 1: "Positive"}
    model = BertForSequenceClassification.from_pretrained(
        BASE, id2label=labels, label2id={v:k for k,v in labels.items()})
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.00015)
    best = float("inf")
    log = dict(sizes=[len(train), len(val), len(test)], history=[])
    for epoch in range(1, 6):
        rng.shuffle(train)
        model.train()
        total = 0.
        for x, y in batches(train, tok):
            optimizer.zero_grad()
            loss = model(**x, labels=y).loss
            total += loss.item() * len(y)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.)
            optimizer.step()
        metrics = evaluate(model, val, tok)
        log["history"].append(dict(epoch=epoch, train_loss=total/len(train),
                                   val_loss=metrics["loss"], val_accuracy=metrics["accuracy"]))
        print(log["history"][-1], flush=True)
        if metrics["loss"] < best:
            best = metrics["loss"]
            log["best_epoch"] = epoch
            model.config.name_or_path = "prajjwal1/bert-tiny"
            model.save_pretrained(ROOT, safe_serialization=True)
            tok.save_pretrained(ROOT)
    saved = BertForSequenceClassification.from_pretrained(ROOT)
    log["test"] = evaluate(saved, test, tok)
    (ROOT / "results.json").write_text(json.dumps(log, indent=2))
    print(log["test"])


if __name__ == "__main__":
    main()
