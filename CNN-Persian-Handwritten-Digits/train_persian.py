import json
import struct
import requests
import torch
import numpy as np
from PIL import Image, ImageOps
from persian import ROOT, network, center


def load(split, n):
    path = ROOT / "data" / (split+".cdb")
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        url = f"https://raw.githubusercontent.com/amir-saniyan/HodaDatasetReader/master/DigitDB/{split}%20{n}.cdb"
        r = requests.get(url,timeout=120)
        r.raise_for_status()
        path.write_bytes(r.content)
    data = path.read_bytes()
    assert struct.unpack_from("<I",data,6)[0] == n and data[522] == 0
    pos = 1024
    images = np.empty((n,1,22,22),dtype=np.uint8)
    labels = []
    samples = set()
    for i in range(n):
        flag,label,w,h,size = struct.unpack_from("<BBBBH",data,pos)
        assert flag==255 and label<10
        pos += 6
        end = pos + size
        pixels = bytearray()
        for row in range(h):
            remaining = w
            color = 0
            while remaining>0:
                run = data[pos]
                pixels.extend(bytes([color])*run)
                pos += 1
                remaining -= run
                color = 255-color
            assert remaining==0
        assert pos == end
        ink = Image.frombytes("L",(w,h),bytes(pixels))
        if split=="Test" and label not in samples:
            samples.add(label)
            sample = ImageOps.expand(ImageOps.invert(ink),10,255)
            sample.save(ROOT/"data"/f"digit_{label}.png")
        images[i,0] = np.asarray(center(ink))
        labels.append(label)
    print(split,len(labels),flush=True)
    return torch.from_numpy(images).float()/255,torch.tensor(labels)


if __name__=="__main__":
    torch.manual_seed(42)
    torch.set_num_threads(4)
    x,y = load("Train",60000)
    model = network()
    opt = torch.optim.Adam(model.parameters(),lr=.003)
    for epoch in range(5):
        if epoch==4:
            opt.param_groups[0]['lr']=.001
        for idx in torch.randperm(len(y)).split(256):
            opt.zero_grad()
            loss = torch.nn.functional.cross_entropy(model(x[idx]),y[idx])
            loss.backward()
            opt.step()
        print(epoch+1,loss.item(),flush=True)
        torch.save(model.state_dict(),ROOT/"persian.pt")
    xt,yt = load("Test",20000)
    model.load_state_dict(torch.load(ROOT/"persian.pt",weights_only=True))
    with torch.inference_mode():
        model.eval()
        pred = torch.cat([model(t).argmax(1) for t in xt.split(256)])
        result = dict(correct=int((pred==yt).sum()),count=len(yt),epochs=5)
        print(result)
        (ROOT/"persian_metrics.json").write_text(json.dumps(result))
