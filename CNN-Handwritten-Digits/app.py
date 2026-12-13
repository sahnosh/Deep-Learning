"""Local RTL interface for single handwritten Persian digits."""
import base64
from io import BytesIO

import streamlit as st
from PIL import Image
from persian import DIGITS, load_model, predict, prepare_image

st.set_page_config(page_title="رقم‌خوان فارسی", page_icon="✍️", layout="wide")

@st.cache_resource
def classifier():
    return load_model()


def thumbnail(image):
    image.thumbnail((300, 300))
    buf = BytesIO()
    image.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def analyze(encoded):
    if not encoded:
        return {}
    try:
        if not isinstance(encoded, str) or len(encoded)>14_000_000:
            return {"error": "حداکثر حجم عکس ۱۰ مگابایت است."}
        raw = base64.b64decode(encoded, validate=True)
        if len(raw)>10*1024*1024:
            return {"error": "حداکثر حجم عکس ۱۰ مگابایت است."}
        original, tile = prepare_image(BytesIO(raw))
    except (OSError, Image.DecompressionBombError, SyntaxError, ValueError) as exc:
        msg = str(exc)
        return {"error": msg if msg.startswith(("رقم", "لطفاً")) else "تصویر خوانده نشد. عکس دیگری انتخاب کنید."}
    scores = predict(classifier(), tile)
    best = sorted(range(10), key=lambda i: scores[i], reverse=True)[:3]
    return dict(original=thumbnail(original), tile=thumbnail(tile),
                ranks=[[DIGITS[i],scores[i]] for i in best])


# The isolated component keeps the entire upload flow in Persian, including errors.
panel = st.components.v2.component("persian_digit_panel", html="""
<main dir="rtl" lang="fa">
<header><div class="mark" aria-hidden="true">۵</div><div>
<h1>تشخیص رقم دست‌نویس فارسی</h1>
<p>عکس یک رقم از ۰ تا ۹ را انتخاب کنید تا مدل آن را بخواند.</p></div></header>
<div class="panels">
<section>
<h2>تصویر دست‌نویس</h2>
<div id="drop">
<svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M12 16V3m-5 5 5-5 5 5M3 15v4q0 2 2 2h14q2 0 2-2v-4"/></svg>
<strong>عکس را اینجا رها کنید</strong>
<input hidden type="file" accept="image/png,image/jpeg,image/webp,image/bmp" aria-label="عکس دست‌نویس">
<button id="pick">انتخاب عکس</button>
<small>تا ۱۰ مگابایت · <bdi>PNG, JPG, WEBP, BMP</bdi></small>
</div>
<div class="samples">آزمایش با نمونه
<button data-n="۷">۷</button><button data-n="۸">۸</button><button data-n="۱">۱</button></div>
<p class="tip">برای نتیجهٔ بهتر، با قلم پررنگ روی کاغذ سفید بنویسید و عکس را دور یک رقم برش دهید.</p>
</section>
<section aria-live="polite">
<div class="row"><h2>نتیجهٔ تشخیص</h2><button hidden id="clear">پاک کردن</button></div>
<div id="empty"><div class="grid">؟</div><strong>در انتظار تصویر</strong><p>پس از انتخاب عکس، رقم و امتیاز مدل را اینجا می‌بینید.</p></div>
<div id="status" hidden></div>
<div id="result" hidden>
<div class="answer"><span>رقم پیش‌بینی‌شده</span><b id="digit"></b></div>
<div class="images"><div><img alt="عکس انتخاب‌شده"><small>عکس شما</small></div>
<div><img alt="تصویر پردازش‌شده"><small>ورودی مدل</small></div></div>
<div id="bars"></div><small id="note"></small>
</div>
</section></div>
<footer>عکس روی همین کمپیوتر پردازش می‌شود و در پوشهٔ پروژه ذخیره نمی‌شود.</footer>
</main>""", css="""
*{box-sizing:border-box}
[hidden]{display:none!important}
main{font:16px/1.85 Tahoma,'Segoe UI',sans-serif;color:#142e43;max-width:1030px;margin:auto;text-align:right}
header,.row,.samples,.answer,.images,.score{display:flex;align-items:center;gap:12px}
header{gap:18px;margin-bottom:24px}
.mark,.grid{display:grid;place-items:center;border-radius:20px;font-weight:bold}
.mark{background:#126a60;color:white;width:68px;height:68px;font-size:44px;flex-shrink:0;transform:rotate(5deg)}
h1,h2,p{margin:0;padding:0;line-height:1.75}
h1{font-size:clamp(21px,3vw,30px)}h2{font-size:19px}
p,small,footer{color:#536779}small,footer{font-size:13px}
.panels{display:grid;grid-template-columns:1fr 1fr;gap:20px}
section{min-width:0;background:white;border:1px solid #dce5ea;border-radius:22px;padding:24px;box-shadow:0 5px 18px #142e4308}
#drop,#empty,#status{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
#drop{margin-top:18px;border:2px dashed #86b9b0;background:#f3fbf9;border-radius:16px;gap:11px;padding:24px 6px}
#drop.over{background:#d3f5ea;border-color:#08796c}
svg{color:#0b796b}
button{cursor:pointer;font:inherit;font-weight:bold;color:#066a5c;background:#e5f5f0;border:0;border-radius:11px;padding:5px 13px}
button:hover{filter:brightness(.93)}button:focus-visible{outline:3px solid #b97718;outline-offset:3px}
#pick{background:#09695e;color:white;padding:8px 34px}
.samples{margin:20px 0;flex-wrap:wrap;font-size:14px}
.samples button{font-size:20px;line-height:36px;width:42px;padding:0}
.tip{font-size:14px;border-top:1px solid #e4eaed;padding-top:14px}
.row,.answer{justify-content:space-between}
#clear{font-size:13px;background:#eef3f6;color:#3b5060}
#empty,#status{min-height:345px;gap:10px}
#empty p{max-width:270px;font-size:14px}
.grid{font-size:60px;width:110px;height:110px;color:#50897f;background:radial-gradient(#cce3de 1.5px,transparent 1.5px) 0 0/12px 12px,#f2faf8;margin-bottom:10px}
.answer{border-radius:14px;background:#e7f7f2;color:#09594e;padding:0 20px;margin:14px 0}
#digit{font-size:48px;line-height:1.55}
.images{justify-content:space-evenly;text-align:center}
img{display:block;object-fit:contain;width:94px;height:94px;border:1px solid #e2e9ed;border-radius:10px}
.images div+div img{image-rendering:pixelated;background:black}
#bars{margin:8px 0}
.score{font-size:14px;line-height:2.1}
.score span{min-width:62px;text-align:left}
progress{width:100%;height:9px;appearance:none;border:none;border-radius:10px;overflow:hidden;background:#e7eff2}
progress::-webkit-progress-bar{background:#e7eff2}
progress::-webkit-progress-value{background:#138375;border-radius:10px}
progress::-moz-progress-bar{background:#138375}
footer{text-align:center;padding:18px 0}
@media(max-width:750px){.panels{grid-template-columns:1fr}section{padding:16px}#empty,#status{min-height:200px}.mark{width:48px;height:48px;font-size:30px}header{gap:10px}header p{font-size:14px}}
""", js="""
export default function({parentElement:root, data, setStateValue}) {
  const q = s => root.querySelector(s)
  const file = q('input'), drop = q('#drop')
  function show(view, text='') {
    for (const id of ['empty','status','result']) q('#'+id).hidden = id!==view
    q('#clear').hidden = view==='empty'
    q('#status').textContent=text
  }
  function send(url) {
    show('status','در حال تشخیص رقم…')
    setStateValue('photo',url.split(',')[1])
  }
  function read(f) {
    if (!f) return
    if (f.size > 10485760 || !f.size) return show('status','یک عکس معتبر تا ۱۰ مگابایت انتخاب کنید.')
    const reader = new FileReader()
    reader.onload = () => send(reader.result)
    reader.onerror = () => show('status','تصویر خوانده نشد.')
    reader.readAsDataURL(f)
  }
  q('#pick').onclick=()=>file.click()
  file.onchange=()=>{read(file.files[0]);file.value=''}
  drop.ondragover=e=>{e.preventDefault();drop.classList.add('over')}
  drop.ondragleave=()=>drop.classList.remove('over')
  drop.ondrop=e=>{e.preventDefault();drop.classList.remove('over');read(e.dataTransfer.files[0])}
  q('#clear').onclick=()=>{show('empty');setStateValue('photo','')}
  for (const btn of root.querySelectorAll('[data-n]')) btn.onclick=()=>{
    const canvas=document.createElement('canvas')
    canvas.width=canvas.height=150
    const ctx=canvas.getContext('2d')
    ctx.fillStyle='white';ctx.fillRect(0,0,150,150)
    ctx.lineWidth=13;ctx.strokeStyle='#192c46';ctx.lineCap=ctx.lineJoin='round'
    const paths={'۷':'M32 28 Q48 73 77 124 Q92 77 118 27','۸':'M29 122 Q54 77 74 28 L119 120','۱':'M70 23 Q81 75 78 125'}
    ctx.stroke(new Path2D(paths[btn.dataset.n]))
    send(canvas.toDataURL())
  }
  if(data?.error) show('status',data.error)
  else if(data?.ranks){
    show('result')
    q('#digit').textContent=data.ranks[0][0]
    const images=root.querySelectorAll('img')
    images[0].src=data.original;images[1].src=data.tile
    const bars=q('#bars')
    bars.replaceChildren()
    for(const [digit,score] of data.ranks){
      const line=document.createElement('div')
      line.className='score'
      const bar=document.createElement('progress'),pct=document.createElement('span')
      bar.max=1;bar.value=score;bar.setAttribute('aria-label','امتیاز رقم '+digit)
      pct.textContent=score.toLocaleString('fa-IR',{style:'percent',maximumFractionDigits:1})
      line.append(digit,bar,pct);bars.append(line)
    }
    q('#note').textContent=data.ranks[0][1]<.75?'نتیجه نامطمئن است. عکس واضح‌تری انتخاب کنید.':'امتیاز مدل برای سه رقم برتر نمایش داده شده است.'
  } else show('empty')
}
""")

photo = st.session_state.get("reader", {}).get("photo", "")
panel(key="reader", data=analyze(photo), on_photo_change=lambda: None)
