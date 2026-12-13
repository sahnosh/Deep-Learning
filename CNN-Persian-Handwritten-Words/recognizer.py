"""Local Bina inference for cropped Persian words."""
from pathlib import Path
import os
import re
from threading import Lock
import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
(ROOT / "temp").mkdir(exist_ok=True)
for name in ("PADDLE_HOME", "XDG_CACHE_HOME", "TEMP", "TMP"):
    os.environ[name] = str(ROOT / "temp")
os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"


def prepare(source):
    with Image.open(source, formats=["PNG","JPEG","WEBP","BMP"]) as image:
        if image.width * image.height > 25000000:
            raise ValueError("اندازهٔ عکس را کوچک‌تر کنید.")
        image = ImageOps.exif_transpose(image)
        image.thumbnail((1650, 850))
        rgba = image.convert("RGBA")
        gray = Image.new("L", image.size, 255)
        gray.paste(rgba.convert("L"), mask=rgba.getchannel("A"))
    arr = np.asarray(gray, dtype=np.float32)
    border = np.concatenate([arr[0],arr[-1],arr[:,0],arr[:,-1]])
    if np.median(border) < 128:
        arr = 255-arr
    lo, hi = np.percentile(arr,[.2,85])
    if hi-lo < 28:
        raise ValueError("نوشته واضح نیست. لطفاً واژه را با قلم پررنگ بنویسید.")
    ink = arr < (lo+hi)/2
    yy = np.flatnonzero(ink.sum(1)>=max(2,round(arr.shape[1]*.002)))
    xx = np.flatnonzero(ink.sum(0)>=max(2,round(arr.shape[0]*.002)))
    if not len(xx) or not len(yy) or xx[-1]-xx[0]<5:
        raise ValueError("واژه پیدا نشد. یک عکس واضح‌تر انتخاب کنید.")
    word = np.clip((arr-lo)*255/(hi-lo),0,255).astype("uint8")
    word = Image.fromarray(word[yy[0]:yy[-1]+1,xx[0]:xx[-1]+1])
    return ImageOps.expand(word, max(2,round(word.height*.055)), 255)


def logical(text):
    groups = re.findall(r"[A-Za-z0-9۰-۹٠-٩.,:/%+\-]+|.",text)
    return "".join(reversed(groups)).translate(str.maketrans("يك","یک")).strip()


class Reader:
    def __init__(self):
        from graph import Graph
        self.net=Graph(DATA)
        self.vocab = [""]+(DATA/"persian_arabic_bina02_dict.txt").read_text(encoding="utf8").splitlines()+[" "]
        self.lock = Lock()

    def forward(self, word, width=768):
        im = np.asarray(word.resize((width,48),Image.Resampling.BILINEAR),dtype=np.float32)/127.5-1
        x = np.repeat(im[None,None],3,1)
        with self.lock:
            y = self.net(x)[0]
        return y

    def run(self, word, width=768):
        return self.decode(self.forward(word,width))

    def decode(self, y):
        ids = y.argmax(-1)
        kept = [i for i,k in enumerate(ids) if k and (not i or k!=ids[i-1])]
        text = logical("".join(self.vocab[ids[i]] for i in kept))
        score = float(np.mean([y[i,ids[i]] for i in kept])) if kept else 0.
        return text,score

    def read(self,word):
        from collections import defaultdict
        votes=defaultdict(list)
        ratio=word.width/word.height
        # Give the line recognizer several evenly spaced instances of the word.
        for count in ([3,4,5,6] if ratio<3.2 else [2,3,4,5]):
            gap=round(word.height*.55)
            stride=word.width+gap
            line=Image.new("L",(stride*count,word.height),255)
            for i in range(count):
                line.paste(word,(i*stride+gap//2,0))
            prob=self.forward(line)
            whole,score=self.decode(prob)
            compact=re.sub(r"\s+","",whole)
            size=len(compact)//count
            if size and compact[:size]*count==compact:
                pieces=[(compact[:size],score)]*count
            else:
                pieces=[self.decode(chunk) for chunk in np.array_split(prob,count)]
            for text,p in pieces:
                t=re.sub(r"\s+","",text).strip("،,.؛:!؟ـ")
                if re.search("[اآبپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی]",t):
                    votes[t].append((p,1/count))
        t,p=self.run(word,320 if ratio<3.4 else 480)
        t=re.sub(r"\s+","",t).strip("،,.؛:!؟ـ")
        if re.search("[اآبپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی]",t):
            votes[t].append((p,.8))
        def rank(t):
            return sum(p*p*w for p,w in votes[t])*(.75 if len(t)==1 else 1)
        return [dict(text=t,score=float(np.mean([p for p,w in votes[t]])),votes=len(votes[t]))
                for t in sorted(votes,key=rank,reverse=True)[:3]]
