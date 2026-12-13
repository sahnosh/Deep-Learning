const $=id=>document.getElementById(id)
const canvas=$('pad').querySelector('canvas'),ctx=canvas.getContext('2d')
let sample=false,lines=[],mode='pen',image=null,version=0,active=null,url=''
function message(text,error=false){
  $('status').textContent=text
  $('status').className=error?'error':''
}
function stats(){
  const val=$('text').value.trim()
  const n=val?val.split(/\s+/).length:0
  $('copy').disabled=$('save').disabled=!n
  $('stats').textContent=n.toLocaleString('fa-IR')+' کلمه'
}
function reset(){
  version++
  $('read').disabled=false
  message($('text').value?'متن قبلی تا خواندن نوشتهٔ جدید باقی می‌ماند.':'آمادهٔ خواندن')
}
function paint(){
  ctx.clearRect(0,0,canvas.width,canvas.height)
  if(sample){
    ctx.font='bold 76px Tahoma'
    ctx.direction='rtl';ctx.textAlign='right';ctx.fillStyle='#172947'
    ctx.fillText('کابل پایتخت افغانستان است.',1660,145)
    ctx.fillText('امروز من به مکتب رفتم.',1660,340)
  }
  ctx.strokeStyle='#182841'
  ctx.lineJoin=ctx.lineCap='round'
  for(const {points,width} of lines){
    ctx.lineWidth=width
    ctx.beginPath()
    ctx.moveTo(...points[0])
    ctx.lineTo(points[0][0]+0.1,points[0][1])
    for (const pt of points)ctx.lineTo(...pt)
    ctx.stroke()
  }
  $('hint').hidden=sample||lines.length>0
  $('undo').disabled=!lines.length
}
function point(e){
  const b=canvas.getBoundingClientRect()
  return [(e.clientX-b.left)*canvas.width/b.width,(e.clientY-b.top)*canvas.height/b.height]
}
canvas.onpointerdown=e=>{
  if(!e.isPrimary||e.button!==0)return
  reset()
  sample=false;active=e.pointerId
  canvas.setPointerCapture(active)
  lines.push({points:[point(e)],width:Number($('width').value)})
  paint()
}
canvas.onpointermove=e=>{
  if(e.pointerId!==active||!lines.length)return
  lines.at(-1).points.push(point(e))
  paint()
}
canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=()=>{active=null}
$('undo').onclick=()=>{lines.pop();paint();reset()}
function release(){
  if(url) URL.revokeObjectURL(url)
  url='';image=null;$('file').value='';$('original').removeAttribute('src')
  $('original').hidden=true;$('prompt').hidden=false
}
$('clear').onclick=()=>{reset();$('count').value='0';if(mode==='pen'){sample=false;lines=[];paint()}else release()}
for(const tab of ['pen','photo'])$(tab).onclick=()=>{
  if(mode===tab)return
  mode=tab;reset();$('clear').textContent=mode==='pen'?'پاک کردن قلم':'حذف عکس'
  for(const t of ['pen','photo'])$(t).setAttribute('aria-pressed',String(t===tab))
  $('tools').hidden=$('pad').hidden=tab!=='pen';$('drop').hidden=tab!=='photo'
}
function load(file){
  if(!file)return
  reset();release()
  if(!['image/png','image/jpeg','image/webp','image/bmp'].includes(file.type)||file.size>10485760||!file.size)
    return message('یک تصویر معتبر تا ۱۰ مگابایت انتخاب کنید.',true)
  image=file;url=URL.createObjectURL(file);$('original').src=url
  $('original').hidden=false;$('prompt').hidden=true
  if(!$('text').value)read()
}
$('pick').onclick=()=>$('file').click()
$('file').onchange=()=>load($('file').files[0])
$('drop').ondragover=e=>{e.preventDefault();$('drop').classList.add('over')}
$('drop').ondragleave=()=>$('drop').classList.remove('over')
$('drop').ondrop=e=>{e.preventDefault();$('drop').classList.remove('over');load(e.dataTransfer.files[0])}

$('example').onclick=()=>{
  if(lines.length&&!confirm('نمونه جایگزین دست‌خط شما شود؟'))return
  reset();lines=[];sample=true;$('count').value='0';paint();read()
}
$('count').onchange=reset
async function read(){
  if(mode==='pen'&&!sample&&!lines.length)return message('ابتدا یک جمله در کادر بنویسید.',true)
  if(mode==='photo'&&!image)return $('file').click()
  if($('text').dataset.changed==='yes'&&$('text').value&&!confirm('متن ویرایش‌شده با نتیجهٔ جدید جایگزین شود؟'))return
  reset()
  const id=version
  $('read').disabled=true
  message('در حال خواندن دست‌خط…')
  $('status').className='busy'
  try{
    const body=mode==='pen'?await new Promise(resolve=>canvas.toBlob(resolve)):image
    const r=await fetch('/read',{method:'POST',headers:{'X-Lines':$('count').value},body})
    const data=await r.json()
    if(version!==id)return
    if(!r.ok)return message(data.error,true)
    const results=data.results
    $('text').value=results.map(x=>x.text).join('\n')
    $('text').dataset.changed='no'
    $('text').rows=Math.min(10,Math.max(2,results.length+1))
    stats()
    const review=results.map((x,i)=>x.score<.80?(i+1).toLocaleString('fa-IR'):'').filter(Boolean)
    message(review.length?'این سطرها را با دقت بررسی کنید — '+review.join('، '):results.length.toLocaleString('fa-IR')+' سطر خوانده شد. متن را پیش از استفاده بررسی کنید.')
    if(window.innerWidth<740)$('result').scrollIntoView({behavior:'smooth',block:'nearest'})
  }catch{if(id===version)message('اتصال برقرار نشد. برنامه را دوباره اجرا کنید.',true)}
  finally{if(id===version)$('read').disabled=false}
}
$('read').onclick=read
$('text').oninput=()=>{reset();$('text').dataset.changed='yes';stats();message('متن ویرایش شد.')}
$('copy').onclick=async()=>{
  try{await navigator.clipboard.writeText($('text').value);message('متن کپی شد.')}
  catch{$('text').select();message('برای کپی کردن، Ctrl + C را فشار دهید.')}
}
$('save').onclick=()=>{
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob(['\uFEFF',$('text').value],{type:'text/plain;charset=utf-8'}))
  a.download='متن فارسی.txt'
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
paint()
stats()
