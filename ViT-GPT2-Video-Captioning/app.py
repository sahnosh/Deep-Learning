import io, json, os, threading, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np
import onnxruntime as ort
from PIL import Image

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / 'model'
lock = threading.Lock()
options = ort.SessionOptions()
options.intra_op_num_threads = 3
options.inter_op_num_threads = 1

def session(name):
    return ort.InferenceSession(str(MODEL / (name+'_model_quantized.onnx')), options, providers=['CPUExecutionProvider'])

encoder, decoder = session('encoder'), session('decoder')
tokens = {n:t for t,n in json.loads((MODEL/'vocab.json').read_text(encoding='utf8')).items()}
visible = list(range(33,127))+list(range(161,173))+list(range(174,256))
byte_map = {chr(i):i for i in visible}
byte_map.update({chr(256+j):i for j,i in enumerate(i for i in range(256) if i not in visible)})

def caption(raw):
    # The browser packs three equally sized RGB frames in temporal order.
    with Image.open(io.BytesIO(raw), formats=['JPEG','PNG']) as image:
        if image.size != (224,672):
            raise ValueError('Expected three 224 px frames')
        pixels = np.asarray(image.convert('RGB'),dtype=np.float32)/127.5-1
    batch = pixels.reshape(3,224,224,3).transpose(0,3,1,2)
    features = encoder.run(None, {'pixel_values':batch})[0]
    hidden = (features[0]*.2+features[1]*.6+features[2]*.2)[None]
    ids = [50256]
    for _ in range(30):
        scores = decoder.run(['logits'], {'input_ids':np.array([ids],dtype=np.int64),'encoder_hidden_states':hidden})[0][0,-1]
        for i in range(1,len(ids)-2):
            if ids[i:i+2]==ids[-2:]:
                scores[ids[i+2]]=-np.inf
        nxt = int(scores.argmax())
        if nxt==50256:
            break
        ids.append(nxt)
    text = bytes(byte_map[c] for n in ids[1:] for c in tokens[n]).decode('utf8','replace').strip().replace(' .','.')
    if not text:
        raise ValueError('empty')
    return text[0].upper()+text[1:]+('' if text[-1] in '.!?' else '.')

class Handler(BaseHTTPRequestHandler):
    def reply(self,body,mime='application/json',code=200):
        self.send_response(code)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        files={'/':('index.html','text/html; charset=utf-8'),'/flower.webm':('flower.webm','video/webm'),'/ui.js':('ui.js','text/javascript; charset=utf-8'),'/style.css':('style.css','text/css')}
        if self.path not in files:
            return self.send_error(404)
        path,mime=files[self.path]
        self.reply((ROOT/path).read_bytes(),mime)

    def do_POST(self):
        if self.path!='/caption' or self.headers.get('X-Caption')!='1':
            return self.send_error(403)
        length = self.headers.get('Content-Length','')
        size = int(length) if length.isdecimal() and len(length)<9 else 0
        if not 0<size<=1048576:
            return self.send_error(413)
        try:
            raw = self.rfile.read(size)
            with lock:
                result=caption(raw)
        except (ValueError, OSError, Image.DecompressionBombError):
            return self.reply(b'{}',code=400)
        self.reply(json.dumps({'caption':result}).encode())

if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',8544),Handler)
    if not os.environ.get('NO_BROWSER'):
        webbrowser.open('http://127.0.0.1:8544/')
    server.serve_forever()
