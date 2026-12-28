from pathlib import Path
import hashlib, urllib.request
root=Path(__file__).resolve().parent
folder=root/'model'
folder.mkdir(exist_ok=True)
target=folder/'deeplab.pth'
def valid(path):
    return path.exists() and hashlib.sha256(path.read_bytes()).hexdigest().startswith('fc3c493d')
if not valid(target):
    partial=folder/'deeplab.part'
    urllib.request.urlretrieve('https://download.pytorch.org/models/deeplabv3_mobilenet_v3_large-fc3c493d.pth',partial)
    if not valid(partial): raise ValueError('Checksum mismatch')
    partial.replace(target)
print('Model verified')
