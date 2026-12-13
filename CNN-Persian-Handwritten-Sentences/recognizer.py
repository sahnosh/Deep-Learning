"""Local Persian handwriting recognition using the Bina line model."""
from pathlib import Path
import re
from threading import Lock
import numpy as np
from PIL import Image, ImageOps, ImageFilter

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'


def load(source):
    with Image.open(source,formats=['PNG','JPEG','WEBP','BMP']) as src:
        if src.width*src.height>25_000_000 or min(src.size)<8:
            raise ValueError("لطفاً تصویری با ابعاد مناسب انتخاب کنید.")
        img=ImageOps.exif_transpose(src)
        img.thumbnail((2400,2300))
        rgba=img.convert('RGBA')
        gray=Image.new('L',rgba.size,255)
        gray.paste(rgba.convert('L'),mask=rgba.getchannel('A'))
    return gray


def normalize(gray):
    arr=np.asarray(gray,dtype=np.float32)
    if np.median(np.r_[arr[0],arr[-1],arr[:,0],arr[:,-1]])<128:
        arr=255-arr
    lo,hi=np.percentile(arr,[.25,84])
    if hi-lo<27:
        raise ValueError("نوشته واضح نیست. با قلم پررنگ روی زمینهٔ روشن بنویسید.")
    if hi-lo<190 or np.std(arr[arr>lo+.65*(hi-lo)])>10:
        small=Image.fromarray(arr.astype('uint8')).resize((max(8,gray.width//6),max(8,gray.height//6)))
        bg=np.asarray(small.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2)).resize(gray.size))
        arr=arr*255/np.maximum(bg,32)
        lo,hi=np.percentile(arr,[.25,84])
    return np.clip((arr-lo)*255/max(hi-lo,1),0,255).astype('uint8')


def runs(mask):
    endpoints=np.flatnonzero(np.diff(np.r_[False,mask,False]))
    return list(zip(endpoints[::2],endpoints[1::2]))


def segment(gray,count=0):
    """Split horizontal baselines at low-ink valleys. Preserve detached dots."""
    a=normalize(gray)
    ink=a<150
    density=ink.sum(axis=1)
    active=np.flatnonzero(density>=max(2,ink.shape[1]*.002))
    if len(active)<3:
        raise ValueError("نوشته پیدا نشد. عکس را دور متن برش دهید.")
    top,bottom=int(active[0]),int(active[-1])+1
    h=bottom-top
    if count>8 or count<0 or h<4*count:
        raise ValueError("تعداد سطرها با تصویر سازگار نیست.")
    cuts=[]
    if count>1:
        for i in range(1,count):
            middle=top+round(h*i/count)
            radius=max(1,round(.35*h/count))
            region=np.arange(middle-radius,middle+radius+1)
            cost=density[region]/max(density.max(),1)+.12*((region-middle)/radius)**2
            cuts.append(int(region[np.argmin(cost)]))
    elif count==0:
        # Estimate pen thickness from vertical ink runs.
        lengths=[e-s for col in ink.T[::4] for s,e in runs(col) if e-s>1]
        stroke=float(np.median(lengths)) if lengths else 2.
        gaps=runs(density[top:bottom]<max(1,ink.shape[1]*.0015))
        limits=[top]+[int(top+(s+e)//2) for s,e in gaps if e-s>=max(3,stroke*.85)]+[bottom]
        groups=[(i,j) for i,j in zip(limits,limits[1:]) if density[i:j].sum()>max(5,density.sum()*.006)]
        major=[(i,j) for i,j in groups if density[i:j].max()>=density.max()*.19]
        for (_,prev),(nxt,_) in zip(major,major[1:]):
            cut=min((p for p in limits if prev<=p<=nxt), key=lambda p: abs(p-(prev+nxt)/2))
            cuts.append(cut)
    if len(cuts)>7:
        raise ValueError("تا ۸ سطر را در یک عکس بفرستید یا تعداد سطرها را تعیین کنید.")
    tiles=[]
    for i,j in zip([top]+cuts,cuts+[bottom]):
        mask=ink[i:j]
        xs=np.flatnonzero(mask.sum(0)>=2)
        ys=np.flatnonzero(mask.sum(1)>=2)
        if len(xs)<5 or len(ys)<3:
            continue
        patch=a[i+ys[0]:i+ys[-1]+1,xs[0]:xs[-1]+1]
        tile=Image.fromarray(patch)
        tiles.append(ImageOps.expand(tile,max(2,round(tile.height*.05)),255))
    if not tiles:
        raise ValueError("نوشته پیدا نشد. تعداد سطرها یا عکس را تغییر دهید.")
    return tiles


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


    def line(self,tile):
        ratio=tile.width/tile.height
        widths=[768] if ratio>=9 else ([448,640,768] if ratio>=5 else [256,320,448])
        options=[self.run(tile,width) for width in widths]
        text,score=max(options,key=lambda pair:pair[1]+.06*sum(t==pair[0] for t,_ in options))
        if ratio>=10:
            # Divide crowded lines near whitespace, then read from right to left.
            density=(np.asarray(tile)<155).sum(0)
            x=np.arange(int(tile.width*.32),int(tile.width*.68))
            cost=np.convolve(density,np.ones(5),mode='same')[x]+((x-tile.width/2)/tile.width)**2
            mid=int(x[cost.argmin()])
            parts=[]
            for left,right in [(mid,tile.width),(0,mid)]:
                part=tile.crop((left,0,right,tile.height))
                parts.append(self.run(part))
            candidate=' '.join(t for t,_ in parts)
            confidence=sum(p for _,p in parts)/2
            if all(t for t,_ in parts) and (confidence>score+.015 or len(text)>83 or ratio>15):
                text,score=candidate,confidence
        return {'text':text,'score':score}

    def read(self,source,count=0):
        tiles=segment(load(source),count)
        lines=[self.line(im) for im in tiles]
        if not any(l['text'] for l in lines):
            raise ValueError("متن خوانده نشد. دست‌خط واضح‌تری را امتحان کنید.")
        return lines
