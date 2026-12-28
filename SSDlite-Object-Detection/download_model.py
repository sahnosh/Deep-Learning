import hashlib, urllib.request
from pathlib import Path
folder=Path(__file__).resolve().parent/'model'
folder.mkdir(exist_ok=True)
target=folder/'ssdlite.pth'
url='https://download.pytorch.org/models/ssdlite320_mobilenet_v3_large_coco-a79551df.pth'
if not target.exists() or not hashlib.sha256(target.read_bytes()).hexdigest().startswith('a79551df'):
    temp=target.with_suffix('.part')
    urllib.request.urlretrieve(url,temp)
    if not hashlib.sha256(temp.read_bytes()).hexdigest().startswith('a79551df'):
        raise ValueError('Model checksum mismatch')
    temp.replace(target)
print('Model verified')
