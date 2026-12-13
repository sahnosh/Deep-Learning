"""A small convolutional classifier for 8 x 8 handwritten digits."""
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import requests
import torch
from torch import nn

ROOT = Path(__file__).resolve().parent
URL = "https://archive.ics.uci.edu/static/public/80/optical+recognition+of+handwritten+digits.zip"


def data():
    path = ROOT / "data/digits.zip"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        response = requests.get(URL, timeout=60)
        response.raise_for_status()
        path.write_bytes(response.content)
    def read(name):
        with ZipFile(path) as z, z.open(name) as file:
            a = torch.from_numpy(np.loadtxt(file, delimiter=",", dtype=np.float32))
        return a[:, :-1].reshape(-1, 1, 8, 8) / 16, a[:, -1].long()
    return read("optdigits.tra"), read("optdigits.tes")


def network():
    return nn.Sequential(
        nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(),
        nn.Flatten(), nn.Linear(32 * 4 * 4, 64), nn.ReLU(),
        nn.Dropout(0.2), nn.Linear(64, 10))


def train(x, y):
    torch.manual_seed(42)
    model = network()
    opt = torch.optim.Adam(model.parameters(), lr=0.002)
    loss_fn = nn.CrossEntropyLoss()
    history = []
    for epoch in range(15):
        total = 0
        for idx in torch.randperm(len(y)).split(64):
            opt.zero_grad()
            loss = loss_fn(model(x[idx]), y[idx])
            loss.backward()
            opt.step()
            total += loss.item() * len(idx)
        history.append(total / len(y))
        print(epoch + 1, round(history[-1], 4), flush=True)
    torch.save(model.state_dict(), ROOT / "digits.pt")
    return history


@torch.inference_mode()
def predict(x):
    model = network()
    model.load_state_dict(torch.load(ROOT / "digits.pt", map_location="cpu", weights_only=True))
    return model.eval()(x).softmax(1)


def evaluate(x, y, history):
    probs = predict(x)
    pred = probs.argmax(1)
    matrix = torch.bincount(10*y + pred, minlength=100).view(10, 10)
    report = dict(correct=int((pred == y).sum()), count=len(y),
                  accuracy=float((pred == y).double().mean()),
                  confusion_matrix=matrix.tolist(), train_loss=history)
    print(report["correct"], len(y), report["accuracy"])
    (ROOT / "metrics.json").write_text(json.dumps(report, indent=2))
    return probs


if __name__ == "__main__":
    torch.set_num_threads(3)
    training, testing = data()
    history = train(*training)
    evaluate(*testing, history)
