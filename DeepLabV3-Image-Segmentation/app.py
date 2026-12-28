import base64, io, json, os, threading, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image, ImageOps
import numpy as np
import torch
from torchvision.models.segmentation import deeplabv3_mobilenet_v3_large, DeepLabV3_MobileNet_V3_Large_Weights
from torchvision.transforms.functional import to_tensor, normalize

ROOT=Path(__file__).resolve().parent
torch.set_num_threads(3)
weights=DeepLabV3_MobileNet_V3_Large_Weights.COCO_WITH_VOC_LABELS_V1
names=weights.meta['categories']
persian=['پس‌زمینه','طیاره','بایسکل','پرنده','قایق','بوتل','بس','موتر','پیشک','چوکی','گاو','میز غذا','سگ','اسب','موترسایکل','انسان','گلدان','گوسفند','مبل','قطار','تلویزیون']
palette=[(0,0,0),(50,135,235),(255,156,50),(215,75,168),(45,175,215),(170,95,225),(245,100,80),(65,145,240),(225,105,185),(235,155,45),(135,95,220),(60,170,160),(30,195,145),(170,130,65),(225,90,95),(45,185,150),(160,120,235),(230,165,65),(230,100,150),(75,140,220),(80,185,210)]
model=deeplabv3_mobilenet_v3_large(weights=None,weights_backbone=None,num_classes=len(names),aux_loss=True)
model.load_state_dict(torch.load(ROOT/'model'/'deeplab.pth',map_location='cpu',weights_only=True))
model.eval()
lock=threading.Lock()

def segment(raw):
    with Image.open(io.BytesIO(raw),formats=['JPEG','PNG','WEBP','BMP']) as src:
        if src.width*src.height>25000000: raise ValueError('Image too large')
        image=ImageOps.exif_transpose(src).convert('RGB')
    original=image.size
    image.thumbnail((768,768),Image.Resampling.LANCZOS)
    if min(image.size)<16: raise ValueError('Image too small')
    x=normalize(to_tensor(image),[.485,.456,.406],[.229,.224,.225])
    with lock, torch.inference_mode():
        labels=model(x[None])['out'][0].argmax(0).numpy().astype(np.uint8)
    colors=np.array([(*c,0 if i==0 else 255) for i,c in enumerate(palette)],dtype=np.uint8)
    mask=Image.fromarray(colors[labels])
    stream=io.BytesIO()
    mask.save(stream,format='PNG')
    counts=np.bincount(labels.ravel(),minlength=len(names))
    classes=[{'id':i,'name':names[i],'fa':persian[i],'color':list(palette[i]),'percent':round(int(n)/labels.size*100,2)}
             for i,n in enumerate(counts) if i and n]
    classes.sort(key=lambda c:-c['percent'])
    return {'mask':base64.b64encode(stream.getvalue()).decode('ascii'),'classes':classes,'width':original[0],'height':original[1]}

class Handler(BaseHTTPRequestHandler):
    def reply(self,data,mime='application/json',status=200):
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        files={'/':('index.html','text/html; charset=utf-8'),'/sample.jpg':('sample.jpg','image/jpeg')}
        if self.path not in files: return self.send_error(404)
        name,mime=files[self.path]
        self.reply((ROOT/name).read_bytes(),mime)
    def do_POST(self):
        if self.path!='/segment' or self.headers.get('X-Segment')!='1': return self.send_error(403)
        n=self.headers.get('Content-Length','')
        if not n.isdecimal() or len(n)>9 or not 0<int(n)<=10485760: return self.send_error(413)
        try: result=segment(self.rfile.read(int(n)))
        except (ValueError,OSError,Image.DecompressionBombError): return self.reply(b'{}',status=400)
        self.reply(json.dumps(result).encode())

if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',8546),Handler)
    if not os.environ.get('NO_BROWSER'): webbrowser.open('http://127.0.0.1:8546/')
    server.serve_forever()
