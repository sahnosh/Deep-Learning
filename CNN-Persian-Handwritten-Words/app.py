"""Word reader for the local machine. Uploads stay in memory."""
import json
import webbrowser
import sys
from io import BytesIO
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from recognizer import ROOT, Reader, prepare
from PIL import Image

HOST="127.0.0.1:8541"
URL="http://"+HOST
ASSETS={"/":("index.html","text/html"),"/ui.js":("ui.js","text/javascript"),"/style.css":("style.css","text/css")}


class Handler(BaseHTTPRequestHandler):
    def reply(self,body,mime="application/json",code=200):
        if isinstance(body,dict):
            body=json.dumps(body,ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type",mime+"; charset=utf-8")
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'self'; img-src 'self' data: blob:; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path not in ASSETS or self.headers.get("Host")!=HOST:
            return self.send_error(404)
        path,mime=ASSETS[self.path]
        self.reply((ROOT/path).read_bytes(),mime)

    def do_POST(self):
        if self.path!="/read" or self.headers.get("Host")!=HOST or self.headers.get("Origin")!=URL:
            return self.send_error(403)
        try:
            size=int(self.headers.get("Content-Length",0))
            if not 0<size<=10485760:
                return self.reply({"error":"یک تصویر تا ۱۰ مگابایت انتخاب کنید."},code=400)
            word=prepare(BytesIO(self.rfile.read(size)))
            results=reader.read(word)
            if not results:
                return self.reply({"error":"نوشته خوانده نشد. دوباره با قلم پررنگ‌تر بنویسید."},code=422)
            return self.reply({"results":results})
        except (ValueError,Image.DecompressionBombError,OSError,SyntaxError,OverflowError) as err:
            msg=str(err)
            return self.reply({"error":msg if msg.startswith(("اندازه","واژه","نوشته")) else "تصویر قابل خواندن نیست."},code=400)


if __name__=="__main__":
    import socket
    if "--headless" not in sys.argv:
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1",8541))==0:
                webbrowser.open(URL)
                sys.exit(0)
    reader=Reader()
    with ThreadingHTTPServer(("127.0.0.1",8541),Handler) as server:
        print(URL,flush=True)
        if "--headless" not in sys.argv:
            webbrowser.open(URL)
        server.serve_forever()
