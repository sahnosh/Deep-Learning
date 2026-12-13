from PIL import ImageFont,ImageDraw,Image
from bidi.algorithm import get_display
import arabic_reshaper
from recognizer import Reader,prepare,ROOT
import io

def sample(text,font="tahoma.ttf"):
    img=Image.new("L",(850,230),255)
    ImageDraw.Draw(img).text((425,105),get_display(arabic_reshaper.reshape(text)),font=ImageFont.truetype(font,90),fill=0,anchor="mm")
    buf=io.BytesIO()
    img.save(buf,format="PNG")
    return prepare(buf)

if __name__=="__main__":
    reader=Reader()
    print(len(reader.vocab),flush=True)
    for label in ["سلام","کتاب","افغانستان","دانشگاه","خانه","کابل","دوست","درخت","محبت","زندگی"]:
        word=sample(label)
        print(label,word.size,[(n,reader.run(word,n)) for n in (768,320,192)],flush=True)
