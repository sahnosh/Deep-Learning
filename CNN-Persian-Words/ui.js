const $=id=>document.getElementById(id)
const canvas=$('pad').querySelector('canvas'),ctx=canvas.getContext('2d')
let lines=[],mode='pen',image=null,version=0,active=null,url=''
function view(panel,message='',badge='آماده'){
  for(const id of ['empty','status','answer'])$(id).hidden=panel!==id
  $('status').textContent=message
  $('badge').textContent=badge
}
function reset(){
  version++
  $('read').disabled=false
  $('text').value=''
  $('choices').replaceChildren()
  $('score').textContent=''
  $('copy').textContent='کپی متن'
  view('empty')
}
function paint(){
  ctx.clearRect(0,0,canvas.width,canvas.height)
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
  $('hint').hidden=lines.length>0
  $('undo').disabled=!lines.length
}
function point(e){
  const b=canvas.getBoundingClientRect()
  return [(e.clientX-b.left)*1080/b.width,(e.clientY-b.top)*550/b.height]
}
canvas.onpointerdown=e=>{
  if(!e.isPrimary||e.button!==0)return
  reset()
  active=e.pointerId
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
$('clear').onclick=()=>{reset();if(mode==='pen'){lines=[];paint()}else release()}
for(const tab of ['pen','photo'])$(tab).onclick=()=>{
  if(mode===tab)return
  mode=tab;reset()
  for(const t of ['pen','photo'])$(t).setAttribute('aria-pressed',String(t===tab))
  $('tools').hidden=$('pad').hidden=tab!=='pen';$('drop').hidden=tab!=='photo'
}
function load(file){
  if(!file)return
  reset();release()
  if(!['image/png','image/jpeg','image/webp','image/bmp'].includes(file.type)||file.size>10485760||!file.size)
    return view('status','یک تصویر معتبر تا ۱۰ مگابایت انتخاب کنید.','خطای فایل')
  image=file;url=URL.createObjectURL(file);$('original').src=url
  $('original').hidden=false;$('prompt').hidden=true
  read()
}
$('pick').onclick=()=>$('file').click()
$('file').onchange=()=>load($('file').files[0])
$('drop').ondragover=e=>{e.preventDefault();$('drop').classList.add('over')}
$('drop').ondragleave=()=>$('drop').classList.remove('over')
$('drop').ondrop=e=>{e.preventDefault();$('drop').classList.remove('over');load(e.dataTransfer.files[0])}
function showText(item){
  $('text').value=item.text
  $('score').textContent='امتیاز مدل  '+item.score.toLocaleString('fa-IR',{style:'percent',maximumFractionDigits:1})
  $('note').textContent=item.votes<2||item.score<.72?'نتیجه نامطمئن است. نقطه‌ها و پیوستگی حروف را بررسی کنید.':'پیش از کپی، واژه را بررسی کنید. امتیاز مدل تضمین درستی نیست.'
  $('copy').textContent='کپی متن'
}
async function read(){
  if(mode==='pen'&&!lines.length)return view('status','ابتدا یک واژه در کادر بنویسید.','بدون نوشته')
  if(mode==='photo'&&!image)return $('file').click()
  reset()
  const id=version
  $('read').disabled=true
  view('status','در حال خواندن دست‌خط…','در حال بررسی')
  try{
    const body=mode==='pen'?await new Promise(resolve=>canvas.toBlob(resolve)):image
    const r=await fetch('/read',{method:'POST',body})
    const result=await r.json()
    if(version!==id)return
    if(!r.ok)return view('status',result.error,'نیاز به بررسی')
    view('answer','','خوانده شد')
    showText(result.results[0])
    if(result.results.length>1){
      const title=document.createElement('small')
      title.textContent='خوانش‌های پیشنهادی'
      $('choices').append(title)
      for(const item of result.results){
        const b=document.createElement('button')
        b.className='soft';b.textContent=item.text;b.onclick=()=>showText(item)
        $('choices').append(b)
      }
    }
  }catch{if(id===version)view('status','اتصال برقرار نشد. برنامه را دوباره اجرا کنید.','خطا')}
  finally{if(id===version)$('read').disabled=false}
}
$('read').onclick=read
$('text').oninput=()=>{$('score').textContent='ویرایش دستی';$('copy').textContent='کپی متن'}
$('copy').onclick=async()=>{
  try{await navigator.clipboard.writeText($('text').value);$('copy').textContent='کپی شد ✓'}
  catch{$('text').select();$('note').textContent='برای کپی کردن، Ctrl + C را فشار دهید.'}
}
paint()
