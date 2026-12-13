from pathlib import Path
import torch
from torch import nn
from PIL import Image, ImageOps
import numpy as np

ROOT = Path(__file__).resolve().parent
DIGITS = "۰۱۲۳۴۵۶۷۸۹"


def center(ink):
    box = ink.getbbox()
    if not box:
        raise ValueError("رقمی پیدا نشد.")
    ink = ImageOps.contain(ink.crop(box), (18, 18), Image.Resampling.BILINEAR)
    tile = Image.new("L", (22, 22))
    tile.paste(ink, ((22-ink.width)//2, (22-ink.height)//2))
    return tile


def network():
    return nn.Sequential(
        nn.Conv2d(1, 8, 3), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(8, 20, 3), nn.ReLU(), nn.MaxPool2d(2),
        nn.Flatten(), nn.Linear(320, 64), nn.ReLU(), nn.Dropout(.15),
        nn.Linear(64, 10))


def prepare_image(file):
    with Image.open(file, formats=["PNG","JPEG","WEBP","BMP"]) as src:
        if src.width*src.height > 25000000:
            raise ValueError("لطفاً عکس کوچک‌تری انتخاب کنید.")
        im = ImageOps.exif_transpose(src)
        im.thumbnail((900,900))
        rgba = im.convert("RGBA")
        white = Image.new("RGB", im.size, "white")
        white.paste(rgba,mask=rgba.getchannel("A"))
    gray = np.asarray(white.convert("L"), dtype=np.float32)
    border = np.concatenate([gray[0],gray[-1],gray[:,0],gray[:,-1]])
    if np.median(border)<128:
        gray = 255-gray
    low, high = np.percentile(gray,[0.2,85])
    if high-low<25:
        raise ValueError("رقم واضح نیست. عکس را نزدیک‌تر و با نور یکنواخت بگیرید.")
    mask = gray < (low+high)/2
    if mask.mean()>.65 or mask.sum()<5:
        raise ValueError("لطفاً فقط یک رقم روی زمینهٔ ساده انتخاب کنید.")
    return white, center(Image.fromarray(mask.astype(np.uint8)*255))


def load_model():
    model = network()
    model.load_state_dict(torch.load(ROOT/"persian.pt",map_location="cpu",weights_only=True))
    return model.eval()


@torch.inference_mode()
def predict(model, tile):
    tensor = torch.tensor(np.asarray(tile),dtype=torch.float32)[None,None]/255
    return model(tensor).softmax(1)[0].tolist()
