"""Train and evaluate by writer. No writer crosses the split boundary."""
import io
import json
import random
import re
from collections import defaultdict
from zipfile import ZipFile
from PIL import Image
import numpy as np
import torch
from torch.nn import functional as F
from letters import ROOT, FORMS, ALPHABET, network, normalize

DATA=ROOT/'data'
SEED=42


def records():
    from fetch import prepare
    prepare()
    with ZipFile(DATA/'letters_33.zip') as archive:
        for name in archive.namelist():
            yield name,archive.read(name)


def dataset():
    groups=defaultdict(dict)
    for name,raw in records():
        m=re.search(r'([^/]+)_Char_(\d+)\.png$',name,re.I)
        if not m: continue
        writer,num=m[1],int(m[2])
        if 1<=num<=62 and num!=61:
            groups[writer][num]=raw
    writers=sorted(w for w in groups if len(groups[w])==61)
    assert len(writers)==33,len(writers)
    random.Random(SEED).shuffle(writers)
    n=round(.12*len(writers))
    print('Writers',len(writers),flush=True)
    datasets=[]
    for subset in [writers[2*n:],writers[n:2*n],writers[:n]]:
        X,Y=[],[]
        for writer in subset:
            for num,raw in sorted(groups[writer].items()):
                try:
                    tile=normalize(Image.open(io.BytesIO(raw)))
                except ValueError:
                    continue
                X.append(np.asarray(tile))
                Y.append(ALPHABET.index(FORMS[num-1]))
        datasets.append((torch.from_numpy(np.stack(X)).float().unsqueeze(1)/255,torch.tensor(Y)))
    return datasets,[len(writers)-2*n,n,n]


def augment(x):
    n=len(x)
    a=torch.eye(2,3).repeat(n,1,1)
    a[:,:,:2]+=torch.randn(n,2,2)*.055
    a[:,:,2]=torch.rand(n,2)*.14-.07
    grid=F.affine_grid(a,x.shape,align_corners=False)
    return F.grid_sample(x,grid,align_corners=False)


@torch.no_grad()
def evaluate(model,x,y):
    model.eval()
    logits=torch.cat([model(b) for b in x.split(256)])
    return float(F.cross_entropy(logits,y)),logits.argmax(1)


def main():
    torch.manual_seed(SEED)
    torch.set_num_threads(4)
    ((x,y),(vx,vy),(tx,ty)),counts=dataset()
    # Optional isolated print samples diversify stroke widths on Windows.
    from PIL import ImageDraw, ImageFont
    fonts="tahoma tahomabd arial arialbd times timesbd segoeui segoeuib trado majalla majallab calibri calibrib simpo simpbdo".split()
    added,classes=[],[]
    for name in fonts:
        try:
            font=ImageFont.truetype(name+".ttf",68)
        except OSError:
            continue
        samples=[]
        for letter in ALPHABET:
            im=Image.new("L",(180,180),255)
            ImageDraw.Draw(im).text((80,80),letter,font=font,anchor="mm",fill=0)
            try:
                samples.append(np.array(normalize(im)))
            except ValueError:
                break
        if len(set(a.tobytes() for a in samples))==len(ALPHABET):
            added.extend(samples)
            classes.extend(range(len(ALPHABET)))
    handwritten=len(y)
    if added:
        x=torch.cat((x,torch.from_numpy(np.stack(added)).float()[:,None]/255))
        y=torch.cat((y,torch.tensor(classes)))
    print('Training:',handwritten,'handwritten and',len(added),'printed',flush=True)
    model=network()
    opt=torch.optim.AdamW(model.parameters(),lr=.003)
    epochs=30 if len(y)<6000 else 16
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00025)
    best=float('inf')
    metrics=dict(printed=len(added),writers=counts,samples=[len(y),len(vy),len(ty)],history=[])
    for epoch in range(1,epochs+1):
        model.train()
        for ix in torch.randperm(len(y)).split(128):
            opt.zero_grad()
            loss=F.cross_entropy(model(augment(x[ix])),y[ix])
            loss.backward()
            opt.step()
        sched.step()
        val,pred=evaluate(model,vx,vy)
        metrics['history'].append([epoch,val,float((pred==vy).float().mean())])
        print(metrics['history'][-1],flush=True)
        if val<best:
            best=val
            metrics['best_epoch']=epoch
            torch.save(model.state_dict(),ROOT/'letters.pt')
    model.load_state_dict(torch.load(ROOT/'letters.pt',weights_only=True))
    _,p=evaluate(model,tx,ty)
    metrics['correct']=int((p==ty).sum())
    metrics['accuracy']=metrics['correct']/len(ty)
    metrics['matrix']=torch.bincount(33*ty+p,minlength=33*33).reshape(33,33).tolist()
    (ROOT/'metrics.json').write_text(json.dumps(metrics,indent=2))
    print(metrics['samples'],metrics['correct'],metrics['accuracy'])


if __name__=='__main__':
    main()
