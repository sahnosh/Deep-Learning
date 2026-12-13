"""Cache only the first 33 MPHD writers' letter images for local research."""
from pathlib import Path
import re
import struct
import zlib
from zipfile import ZipFile
import requests

DATA=Path(__file__).resolve().parent/'data'
URL='https://zenodo.org/records/22659290/files/MPHD.zip'


def prepare():
    DATA.mkdir(exist_ok=True)
    target=DATA/'letters_33.zip'
    if target.exists():
        return
    archive=DATA/'MPHD.zip'
    if archive.exists():
        with archive.open('rb') as f:
            buf=f.read(37547192)
    else:
        r=requests.get(URL,headers={'Range':'bytes=0-37547191'},timeout=180)
        r.raise_for_status()
        buf=r.content
    pos=0
    samples={}
    while pos+30<=len(buf):
        header,method,crc,n,length,extra=struct.unpack_from('<4s4xH4xII4xHH',buf,pos)
        if header!=b'PK\x03\x04':
            raise ValueError('Unexpected MPHD archive structure')
        name=buf[pos+30:pos+30+length].decode(errors='replace')
        pos+=30+length+extra
        if pos+n>len(buf): break
        match=re.search(r'/(\d+)_Char_(\d+)\.png$',name,re.I)
        if match and 1<=int(match[1])<=33 and 1<=int(match[2])<=62 and int(match[2])!=61:
            raw=buf[pos:pos+n]
            if method==8: raw=zlib.decompress(raw,-15)
            if zlib.crc32(raw)!=crc: raise ValueError('Corrupt image')
            samples[name.rsplit('/',1)[1]]=raw
        pos+=n
    if len(samples)!=2013: raise ValueError('Incomplete character subset')
    with ZipFile(target.with_suffix('.tmp'),'w') as out:
        for name,data in samples.items():
            out.writestr(name,data)
    target.with_suffix('.tmp').replace(target)


if __name__=='__main__':
    prepare()
