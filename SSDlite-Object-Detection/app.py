import io, json, threading, webbrowser, os
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image, ImageOps
import torch
from torchvision.models.detection import ssdlite320_mobilenet_v3_large, SSDLite320_MobileNet_V3_Large_Weights
from torchvision.transforms.functional import to_tensor

ROOT=Path(__file__).resolve().parent
torch.set_num_threads(3)
weights=SSDLite320_MobileNet_V3_Large_Weights.COCO_V1
model=ssdlite320_mobilenet_v3_large(weights=None,weights_backbone=None,num_classes=len(weights.meta['categories']))
model.load_state_dict(torch.load(ROOT/'model'/'ssdlite.pth',map_location='cpu',weights_only=True))
model.eval()
lock=threading.Lock()
fa={'person':'انسان','bicycle':'بایسکل','car':'موتر','motorcycle':'موترسایکل','airplane':'طیاره','bus':'بس','train':'قطار','truck':'کامیون','boat':'قایق','bird':'پرنده','cat':'پیشک','dog':'سگ','horse':'اسب','sheep':'گوسفند','cow':'گاو','elephant':'فیل','bear':'خرس','zebra':'گورخر','giraffe':'زرافه','backpack':'کوله‌پشتی','umbrella':'چتر','handbag':'کیف','bottle':'بوتل','chair':'چوکی','couch':'مبل','potted plant':'گلدان','dining table':'میز غذا','tv':'تلویزیون','laptop':'لپ‌تاپ','cell phone':'موبایل','book':'کتاب','clock':'ساعت','cup':'پیاله','bowl':'کاسه','banana':'کیله','apple':'سیب','orange':'مالته',' sandwich':'ساندویچ','pizza':'پیتزا','cake':'کیک','keyboard':'کیبورد','mouse':'ماوس','remote':'کنترول','bed':'تخت','frisbee':'فریزبی','sports ball':'توپ','skateboard':'اسکیت‌برد','suitcase':'چمدان','traffic light':'چراغ ترافیک','stop sign':'علامت توقف','fire hydrant':'شیر آتش‌نشانی','bench':'نیمکت','train':'قطار','teddy bear':'خرس عروسکی','vase':'گلدان','scissors':'قیچی','sink':'سینک','refrigerator':'یخچال','oven':'فر','microwave':'مایکروویو','toilet':'تشناب'}

def detect(raw):
    with Image.open(io.BytesIO(raw),formats=['JPEG','PNG','WEBP','BMP']) as src:
        if src.width*src.height>25000000: raise ValueError('size')
        im=ImageOps.exif_transpose(src).convert('RGB')
    with lock, torch.inference_mode():
        result=model([to_tensor(im)])[0]
    w,h=im.size
    items=[]
    for box,score,label in zip(result['boxes'].tolist(),result['scores'].tolist(),result['labels'].tolist()):
        if score<.15: continue
        name=weights.meta['categories'][label]
        items.append({'box':[max(0,min(1,v/(w if i%2==0 else h))) for i,v in enumerate(box)],'score':round(score,4),'label':name,'fa':fa.get(name,name)})
    return {'width':w,'height':h,'objects':items}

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
        if self.path!='/detect' or self.headers.get('X-Detect')!='1': return self.send_error(403)
        n=self.headers.get('Content-Length','')
        if not n.isdecimal() or len(n)>9 or not 0<int(n)<=10485760: return self.send_error(413)
        try: result=detect(self.rfile.read(int(n)))
        except (ValueError,OSError,Image.DecompressionBombError):
            return self.reply(b'{}',status=400)
        self.reply(json.dumps(result).encode())

if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',8545),Handler)
    if not os.environ.get('NO_BROWSER'): webbrowser.open('http://127.0.0.1:8545/')
    server.serve_forever()
