"""Replay held-out evaluation through both the network and the PNG reader."""
from letters import ROOT, read_image, load_model, ALPHABET
from train import records, evaluate, dataset, SEED
from PIL import Image
from io import BytesIO
import json
import random
import numpy as np
import torch

model=load_model()
(_,_,(x,y)),counts=dataset()
_,p=evaluate(model,x,y)
metrics=json.loads((ROOT/'metrics.json').read_text())
assert counts==metrics['writers']
assert torch.bincount(33*y+p,minlength=1089).reshape(33,33).tolist()==metrics['matrix']
writers=list(range(1,34))
random.Random(SEED).shuffle(writers)
images=dict(records())
tiles=[np.asarray(read_image(BytesIO(images[f'{w:03}_Char_{i:02}.png']))[1])
       for w in writers[:4] for i in range(1,63) if i!=61]
assert torch.equal(torch.from_numpy(np.stack(tiles)).float()[:,None]/255,x)
try:
    buf=BytesIO()
    Image.new('L',(100,100),255).save(buf,format='PNG')
    read_image(buf)
    raise AssertionError('Empty image accepted')
except ValueError:
    pass
print(len(ALPHABET),len(y),int((p==y).sum()),'PNG and blank image checks passed')
