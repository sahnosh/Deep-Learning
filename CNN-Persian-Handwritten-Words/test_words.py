from recognizer import Reader,prepare
from probe import sample as printed
reader=Reader()
ok=total=0
from PIL import Image, ImageDraw
import requests, xml.etree.ElementTree as ET, io
from pathlib import Path
URL='http://127.0.0.1:8541'
cases={100:([2,8,11,15,21,22,25],['با','بگیرم.','یک','قوت','بشقاب','سر','ساعت']),
       10028:([1,6,8,13,21,25,29,34,38],["و","گونه","به","کمسیون","نمی‌گردد.","این","طرح‌ها","ارجاع","لوایح"]),
       10030:([4,8,11,14],['کشف','شیشه','از','قوم'])}
for sample,(cuts,words) in cases.items():
    path=Path('temp')/f'{sample}.inkml'
    if not path.exists():
        r=requests.get(f'https://raw.githubusercontent.com/SLTLabAUT/POH-Db/main/Writepads/WordGroup/{sample}.inkml',timeout=45)
        r.raise_for_status()
        path.write_bytes(r.content)
    lines=[[tuple(map(float,p.split()[:2])) for p in t.text.split(',') if p.strip()] for t in ET.parse(path).iter() if t.tag.endswith('trace')]
    start=0
    for end,label in zip(cuts,words):
        group=lines[start:end]
        start=end
        xs,ys=zip(*(p for line in group for p in line))
        s=170/(max(ys)-min(ys))
        im=Image.new('L',(int((max(xs)-min(xs))*s)+60,230),255)
        draw=ImageDraw.Draw(im)
        for line in group:
            pts=[(int((x-min(xs))*s)+30,int((y-min(ys))*s)+30) for x,y in line]
            draw.line(pts,width=10,fill=0,joint='curve')
            for x,y in pts: draw.ellipse((x-5,y-5,x+5,y+5),fill=0)
        buf=io.BytesIO()
        im.save(buf,format='PNG')
        opts=reader.read(prepare(buf))
        same=bool(opts and opts[0]['text'].replace('‌','')==label.rstrip('.').replace('‌',''))
        print(label,[r['text'] for r in opts],flush=True)
        ok+=int(same)
        total+=1
print('handwritten',ok,total)
for label in ["سلام","کتاب","افغانستان","دانشگاه","خانه","کابل","دوست","درخت","محبت","زندگی"]:
    print(label,reader.read(printed(label))[:1],flush=True)
