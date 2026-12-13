from pathlib import Path
import struct, zlib,json,io
from PIL import Image
from recognizer import Reader, segment
import re
reader=Reader()
refs={}
pairs=[]
path=Path(__file__).resolve().parent/'temp/sample.part'
if not path.exists():
    import urllib.request
    path.parent.mkdir(exist_ok=True)
    req=urllib.request.Request('https://zenodo.org/api/records/22659290/files/MPHD.zip/content',headers={'Range':'bytes=0-2047999'})
    with urllib.request.urlopen(req,timeout=90) as response:
        path.write_bytes(response.read(2048000))
buf=path.read_bytes()
pos=0
while pos+30<=len(buf):
    header,method,crc,n,length,extra=struct.unpack_from('<4s4xH4xII4xHH',buf,pos)
    if header!=b'PK\x03\x04':break
    name=buf[pos+30:pos+30+length].decode(errors='replace')
    pos+=30+length+extra
    if pos+n>len(buf):break
    raw=buf[pos:pos+n]
    pos+=n
    if method==8:raw=zlib.decompress(raw,-15)
    assert zlib.crc32(raw)==crc
    if name.endswith('.json'):
        info=json.loads(raw.decode('utf-8-sig'))
        for key in ['text1','text2']:
            section=info[key]
            for i,label in enumerate(section['lines']['text'],1):
                refs[section['image'][:-4]+f'-Line{i}.png']=label
    if name.endswith('.png') and 'Line' in name:
        pairs.append((refs[Path(name).name],raw))

def norm(text):
    return re.sub(r'[\s\u200c]+','',text.translate(str.maketrans('يك','یک')))

def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        prev=row
        row=[i]
        for j,y in enumerate(b,1):
            row.append(min(row[-1]+1,prev[j]+1,prev[j-1]+int(x!=y)))
    return row[-1]

if __name__=='__main__':
    results=[]
    for i,(label,raw) in enumerate(pairs):
        lines=reader.read(io.BytesIO(raw))
        found=' '.join(line['text'] for line in lines)
        err=distance(norm(label),norm(found))
        print(i,len(lines),err,found[:75],flush=True)
        results.append([err,len(norm(label))])
    print('edits,characters,exact',sum(a for a,b in results),sum(b for a,b in results),sum(a==0 for a,b in results))
    for num in (2,3,5):
        images=[Image.open(io.BytesIO(raw)).convert('L') for _,raw in pairs[:num]]
        page=Image.new('L',(max(i.width for i in images),sum(i.height+20 for i in images)),255)
        y=0
        for im in images:
            page.paste(im,(0,y));y+=im.height+20
        print('segmentation',num,len(segment(page)),len(segment(page,num)))
