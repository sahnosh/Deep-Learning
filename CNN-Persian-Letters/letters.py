"""Isolated Persian letter classification on the MPHD character set."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
import torch
from torch import nn

ROOT = Path(__file__).resolve().parent
ALPHABET = "اآبپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی"
# One-based MPHD character indices. Skip 61 (initial yeh with hamza).
FORMS = "آاببپپتتثثججچچححخخدذرزژسسششصصضضطظعععغغغففققککگگللممننوهههههیئی"
assert len(FORMS)==62 and len(ALPHABET)==33


def normalize(im):
    a = np.asarray(im.convert("L"),dtype=np.float32)
    if min(a.shape)<6:
        raise ValueError("تصویر خیلی کوچک است.")
    if np.median(np.concatenate((a[0],a[-1],a[:,0],a[:,-1])))<128:
        a = 255-a
    lo, hi = np.percentile(a,[.4,86])
    if hi-lo<32:
        raise ValueError("حرف واضح نیست. لطفاً روی زمینهٔ ساده و با قلم پررنگ بنویسید.")
    mask = a < (lo+hi)/2
    if mask.sum()<4 or mask.mean()>.70:
        raise ValueError("لطفاً تنها یک حرف را در تصویر قرار دهید.")
    # Keep detached dots. Ignore isolated specks when determining the crop.
    rows = np.flatnonzero(mask.sum(1)>=max(2,round(a.shape[1]*.003)))
    cols = np.flatnonzero(mask.sum(0)>=max(2,round(a.shape[0]*.003)))
    if not len(rows) or not len(cols):
        raise ValueError("حرف پیدا نشد. تصویر دیگری انتخاب کنید.")
    glyph = mask[rows[0]:rows[-1]+1,cols[0]:cols[-1]+1]
    ink = Image.fromarray(glyph.astype('uint8')*255)
    ratio = max(.12,min(8,ink.width/ink.height))
    w,h = (24,max(3,round(24/ratio))) if ratio>=1 else (max(3,round(24*ratio)),24)
    tile = Image.new("L",(28,28))
    tile.paste(ink.resize((w,h),Image.Resampling.BILINEAR),((28-w)//2,(28-h)//2))
    return tile


def read_image(file):
    with Image.open(file, formats=["PNG","JPEG","WEBP","BMP"]) as source:
        if source.width*source.height>25000000:
            raise ValueError("اندازهٔ عکس را کوچک‌تر کنید.")
        img=ImageOps.exif_transpose(source)
        img.thumbnail((850,850))
        rgba=img.convert("RGBA")
        bg=Image.new("RGB",rgba.size,"white")
        bg.paste(rgba,mask=rgba.getchannel("A"))
        return bg,normalize(bg)


def network():
    layers=[]
    for a,b in [(1,16),(16,32),(32,64)]:
        layers.extend([nn.Conv2d(a,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.ReLU(),nn.MaxPool2d(2)])
    return nn.Sequential(*layers,nn.Flatten(),nn.Linear(576,128),nn.ReLU(),nn.Dropout(.25),nn.Linear(128,len(ALPHABET)))


def load_model():
    torch.set_num_threads(3)
    model=network()
    model.load_state_dict(torch.load(ROOT/'letters.pt',map_location='cpu',weights_only=True))
    return model.eval()


@torch.inference_mode()
def classify(model,tile):
    x=torch.tensor(np.asarray(tile),dtype=torch.float32)[None,None]/255
    return model(x).softmax(1)[0].tolist()
