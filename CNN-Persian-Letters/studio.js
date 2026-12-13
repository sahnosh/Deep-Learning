export default function({parentElement:root, data, setStateValue}){
  const q=s=>root.querySelector(s), paper=q('#paper'), drop=q('#drop')
  const canvas=q('canvas'),ctx=canvas.getContext('2d'),file=q('input')
  const names='الف,آی با کلاه,ب,پ,ت,ث,جیم,چ,ح,خ,دال,ذال,ر,ز,ژ,سین,شین,صاد,ضاد,طا,ظا,عین,غین,ف,قاف,کاف,گاف,لام,میم,نون,واو,ه,ی'.split(',')
  const ui=canvas.letterState??={lines:[],mode:'draw',photo:null,serial:null}
  const alphabet=q('#alphabet')
  alphabet.replaceChildren()
  for(const c of data.alphabet){
    const el=document.createElement('span');el.textContent=c;alphabet.append(el)
  }
  function show(id,text=''){
    for(const item of ['idle','answer','status'])q('#'+item).hidden=id!==item
    q('#badge').textContent=id==='idle'?'در انتظار ورودی':id==='answer'?'پیش‌بینی مدل':'وضعیت'
    q('#status').textContent=text
  }
  function paint(){
    ctx.clearRect(0,0,720,420)
    ctx.strokeStyle='#242041';ctx.lineCap=ctx.lineJoin='round';ctx.lineWidth=21
    for(const line of ui.lines){
      ctx.beginPath();ctx.moveTo(...line[0]);ctx.lineTo(line[0][0]+.1,line[0][1])
      for(const xy of line)ctx.lineTo(...xy)
      ctx.stroke()
    }
    q('#hint').hidden=!!ui.lines.length
    q('#undo').disabled=!ui.lines.length
  }
  function reset(){ui.serial=null;show('idle')}
  function mode(key){
    ui.mode=key
    paper.hidden=q('#undo').hidden=key!=='draw'
    drop.hidden=key!=='upload'
    for(const name of ['draw','upload'])q('#'+name).setAttribute('aria-pressed',String(name===key))
    q('#prompt').hidden=!!ui.photo;q('#original').hidden=!ui.photo
    if(ui.photo)q('#original').src=ui.photo
    paint()
  }
  for(const tab of ['draw','upload'])q('#'+tab).onclick=()=>{if(ui.mode!==tab){mode(tab);reset()}}
  function point(e){
    const r=canvas.getBoundingClientRect()
    return [(e.clientX-r.left)*720/r.width,(e.clientY-r.top)*420/r.height]
  }
  canvas.onpointerdown=e=>{
    if(!e.isPrimary||e.button!==0)return
    reset();canvas.setPointerCapture(e.pointerId)
    ui.lines.push([point(e)]);paint()
  }
  canvas.onpointermove=e=>{
    if(canvas.hasPointerCapture(e.pointerId)){ui.lines.at(-1).push(point(e));paint()}
  }
  canvas.onpointerup=e=>{if(canvas.hasPointerCapture(e.pointerId))canvas.releasePointerCapture(e.pointerId)}
  q('#undo').onclick=()=>{ui.lines.pop();paint();reset()}
  q('#clear').onclick=()=>{
    ui.lines=[];ui.photo=null;file.value='';q('#original').removeAttribute('src')
    reset();mode(ui.mode);setStateValue('request',{})
  }
  function send(url){
    if(!url)return
    ui.serial=Date.now()
    show('status','در حال خواندن حرف…')
    setStateValue('request',{image:url.split(',')[1],serial:ui.serial})
  }
  q('#submit').onclick=()=>{
    if(ui.mode==='upload'){
      if(ui.photo)send(ui.photo);else file.click()
    }else if(!ui.lines.length)show('status','ابتدا یک حرف در کادر بنویسید.')
    else send(canvas.toDataURL('image/png'))
  }
  function read(f){
    if(!f)return
    reset()
    if(!/^image\/(png|jpeg|webp|bmp)$/.test(f.type)||f.size>10485760||!f.size)
      return show('status','یک تصویر معتبر تا ۱۰ مگابایت انتخاب کنید.')
    const reader=new FileReader()
    reader.onload=()=>{ui.photo=reader.result;mode('upload');send(ui.photo)}
    reader.onerror=()=>show('status','خواندن فایل امکان‌پذیر نبود.')
    reader.readAsDataURL(f)
  }
  q('#pick').onclick=()=>file.click()
  file.onchange=()=>{read(file.files[0]);file.value=''}
  drop.ondragover=e=>{e.preventDefault();drop.classList.add('over')}
  drop.ondragleave=()=>drop.classList.remove('over')
  drop.ondrop=e=>{e.preventDefault();drop.classList.remove('over');read(e.dataTransfer.files[0])}
  mode(ui.mode)
  if(data.serial && data.serial===ui.serial){
    if(data.error)return show('status',data.error)
    if(!data.top)return
    show('answer')
    const [letter,score]=data.top[0]
    q('#letter').textContent=letter
    q('#name').textContent=names[data.alphabet.indexOf(letter)]
    q('#tile').src='data:image/png;base64,'+data.tile
    const scores=q('#scores');scores.replaceChildren()
    for(const [glyph,value] of data.top){
      const line=document.createElement('div'),bar=document.createElement('progress')
      const label=document.createElement('b'),pct=document.createElement('span')
      line.className='score';label.textContent=glyph;bar.value=value;bar.max=1
      bar.setAttribute('aria-label','امتیاز '+glyph)
      pct.textContent=value.toLocaleString('fa-IR',{style:'percent',maximumFractionDigits:1})
      line.append(label,bar,pct);scores.append(line)
    }
    q('#note').textContent=score<.70?'نتیجه نامطمئن است. جای نقطه‌ها و شکل حرف را بررسی کنید.':'این درصدها امتیاز مدل‌اند و ممکن است پیش‌بینی اشتباه باشد.'
  }
}
