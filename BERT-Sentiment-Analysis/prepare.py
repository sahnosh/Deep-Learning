"""Download public training inputs into the local project cache."""
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "inputs"
BASE = CACHE / "bert-tiny"
REV = "6f75de8b60a9f8a2fdf7b69cbd86d9e64bcb3837"


def prepare():
    BASE.mkdir(parents=True, exist_ok=True)
    files = {CACHE / "reviews.zip": "https://archive.ics.uci.edu/static/public/331/sentiment+labelled+sentences.zip"}
    for name in ("config.json", "vocab.txt", "pytorch_model.bin"):
        files[BASE / name] = f"https://huggingface.co/prajjwal1/bert-tiny/resolve/{REV}/{name}"
    for path, url in files.items():
        if not path.exists():
            print("Downloading", path.name, flush=True)
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            tmp = path.with_suffix(".part")
            tmp.write_bytes(r.content)
            tmp.replace(path)
        print(path.name, path.stat().st_size, flush=True)


if __name__ == "__main__":
    prepare()
