const $=id=>document.getElementById(id),player=$('player'),scan=document.createElement('video')
const subtitles=player.addTextTrack('captions','English','en')
subtitles.mode='showing'
function syncTrack(){
 for(const cue of Array.from(subtitles.cues||[]))subtitles.removeCue(cue)
 for(const r of rows)if(r.text.trim()){
  const cue=new VTTCue(r.start/1000,r.end/1000,r.text.replaceAll('&','&amp;').replaceAll('<','&lt;'))
  subtitles.addCue(cue)
 }
}
scan.muted=true;scan.preload='auto';scan.playsInline=true
let url='',rows=[],busy=false,stop=false,ready=false,edited=false
const digits=n=>n.toLocaleString('fa'), pad=(n,len=2)=>String(n).padStart(len,'0')
function stamp(ms){return '00:'+pad(Math.floor(ms/60000))+':'+pad(Math.floor(ms/1000)%60)+','+pad(ms%1000,3)}
const short=t=>stamp(t).slice(3,8)+(t%1000?'.'+pad(t%1000,3).replace(/0+$/,''):'')
function state(t,e=false){$('state').textContent=t;$('state').className=e?'error':''}
function controls(){
 $('choose').disabled=$('sample').disabled=$('step').disabled=busy
 $('go').disabled=!ready||stop;$('go').textContent=busy&&ready?'توقف پردازش':'توصیف ویدیو'
 $('go').classList.toggle('stop',busy&&ready)
 for(let id of ['copy','txt','srt'])$(id).disabled=!rows.some(r=>r.text.trim())
 $('total').textContent=digits(rows.length)+' بخش'
}
function empty(t){$('list').replaceChildren();let el=document.createElement('div');el.className='empty';el.textContent=t;$('list').append(el)}
function resize(el){el.style.height='auto';el.style.height=el.scrollHeight+'px'}
function active(){
 const t=player.currentTime*1000
 for(const r of rows)r.node.classList.toggle('active',t>=r.start&&t<r.end)
}
player.ontimeupdate=active
window.onresize=()=>rows.forEach(r=>resize(r.area))
function add(start,end,text){
 if(!rows.length)$('list').replaceChildren()
 const node=document.createElement('div')
 node.className='cue'
 node.innerHTML='<div class="row"><span></span><button class="time"></button></div><textarea rows="1" dir="auto" lang="en"></textarea>'
 const area=node.querySelector('textarea'),btn=node.querySelector('button')
 const row={start,end,text,node,area}
 rows.push(row);syncTrack()
 node.querySelector('span').textContent='بخش '+digits(rows.length)
 btn.textContent='▶ '+short(start)+' – '+short(end)
 btn.onclick=()=>{player.currentTime=start/1000;player.play().catch(()=>{})}
 area.setAttribute('aria-label','توضیح بخش '+digits(rows.length))
 area.value=text;area.oninput=()=>{row.text=area.value;syncTrack();edited=true;resize(area);controls()}
 $('list').append(node);resize(area);active();controls()
}
function waitFor(event,action){
 return new Promise((resolve,reject)=>{
  const timer=setTimeout(fail,15000)
  function close(){clearTimeout(timer);scan.removeEventListener(event,ok);scan.removeEventListener('error',fail)}
  function ok(){close();resolve()}
  function fail(){close();reject(Error('video'))}
  scan.addEventListener(event,ok);scan.addEventListener('error',fail);action()
 })
}
function check(){if(stop)throw Error('stop')}
async function seek(ms){
 check()
 const t=Math.min(Math.max(0,scan.duration-.04),ms/1000)
 if(scan.readyState<2||Math.abs(scan.currentTime-t)>.0001)await waitFor('seeked',()=>scan.currentTime=t)
 check()
}
function canvas(w,h){let c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d',{willReadFrequently:true})}
const small=canvas(24,14),strip=canvas(224,672)
async function cuts(duration){
 let step=Number($('step').value)*1000,points=[0]
 if(step){for(let t=step;t<duration;t+=step)points.push(t)}
 else{
  let prev
  for(let t=0;t<duration;t+=1000){
   await seek(Math.min(t+350,duration-1))
   small.drawImage(scan,0,0,24,14)
   let pixels=small.getImageData(0,0,24,14).data,diff=0
   if(prev)for(let i=0;i<pixels.length;i++)diff+=Math.abs(prev[i]-pixels[i])
   let gap=t-points.at(-1)
   if(duration-t>=1000&&gap>=1000&&(diff/(24*14*3)>42||gap>=8000))points.push(t)
   prev=pixels;$('progress').value=.15*(t/duration)
  }
 }
 points.push(duration);return points
}
async function run(){
 if(busy){stop=true;controls();state('در حال توقف…');return}
 if(!ready||edited&&!confirm('متن ویرایش‌شده جایگزین شود؟'))return
 edited=false;rows=[];syncTrack();busy=true;controls();empty('در حال بررسی ویدیو…');state('در حال جداسازی بخش‌ها…');$('progress').value=0
 try{
  let points=await cuts(Math.round(scan.duration*1000))
  for(let i=1;i<points.length;i++){
   let a=points[i-1],b=points[i]
   state('توصیف بخش '+digits(i)+' از '+digits(points.length-1))
   for(let j=0;j<3;j++){
    await seek(a+(b-a)*[.2,.5,.8][j])
    strip.drawImage(scan,0,j*224,224,224)
   }
   const blob=await new Promise(resolve=>strip.canvas.toBlob(resolve,'image/jpeg',.94))
   check()
   const res=await fetch('/caption',{method:'POST',headers:{'X-Caption':'1'},body:blob})
   if(!res.ok)throw Error('model')
   let {caption}=await res.json()
   check();add(a,b,caption);$('progress').value=.15+.85*i/(points.length-1)
  }
  state('آمادهٔ ویرایش')
 }catch(e){
  if(!rows.length)empty('برای شروع، توصیف ویدیو را بزنید.')
  state(stop?'پردازش متوقف شد':e.message==='video'?'خواندن این ویدیو ممکن نشد.':'خطا در پردازش، دوباره تلاش کنید.',!stop)
 }finally{stop=busy=false;controls()}
}
async function load(file){
 if(busy||edited&&!confirm('ویدیوی جدید جایگزین شود؟'))return
 busy=true;ready=edited=false;rows=[];syncTrack();controls();empty('در انتظار ویدیو…');state('بارگذاری ویدیو…')
 $('progress').value=0;$('info').textContent=''
 $('name').textContent=file?file.name:'ویدیوی نمونه'
 player.pause()
 if(url)URL.revokeObjectURL(url)
 try{
  if(!file){const r=await fetch('/flower.webm');if(!r.ok)throw Error();file=await r.blob()}
  url=URL.createObjectURL(file);player.src=url
  await waitFor('loadeddata',()=>{scan.src=url;scan.load()})
  if(!scan.videoWidth||!Number.isFinite(scan.duration)||scan.duration<.1)throw Error()
  if(scan.duration>300){state('ویدیو باید حداکثر ۵ دقیقه باشد.',true);return}
  $('info').textContent=scan.videoWidth+' × '+scan.videoHeight+'  ·  '+short(Math.round(scan.duration*1000))
  ready=true;state('آمادهٔ پردازش');empty('برای شروع، توصیف ویدیو را بزنید.')
 }catch{state('فایل قابل خواندن نیست. MP4 یا WebM دیگری را امتحان کنید.',true)}
 finally{busy=false;controls()}
 if(ready){subtitles.mode='showing';if(scan.duration<=30)run()}
}
function exportText(srt){
 return rows.filter(r=>r.text.trim()).map((r,i)=>{
  const text=r.text.trim().replace(/\s*\n\s*/g,' ')
  return srt?[i+1,stamp(r.start)+' --> '+stamp(r.end),text].join('\r\n'):'['+short(r.start)+' – '+short(r.end)+'] '+text
 }).join(srt?'\r\n\r\n':'\r\n')+'\r\n'
}
function save(ext){
 const link=document.createElement('a')
 link.href=URL.createObjectURL(new Blob([exportText(ext==='srt')],{type:'text/plain;charset=utf-8'}))
 link.download='captions.'+ext;link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1500)
}
$('txt').onclick=()=>save('txt');$('srt').onclick=()=>save('srt')
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(exportText(false));state('متن کپی شد')}catch{state('از گزینهٔ ذخیرهٔ متن استفاده کنید.',true)}}
$('go').onclick=run;$('sample').onclick=()=>load(null)
$('choose').onclick=()=>$('file').click()
$('file').onchange=e=>{if(e.target.files.length)load(e.target.files[0]);e.target.value=''}
const drop=$('drop')
drop.ondragover=e=>{e.preventDefault();drop.classList.add('over')}
drop.ondragleave=()=>drop.classList.remove('over')
drop.ondrop=e=>{e.preventDefault();drop.ondragleave();if(e.dataTransfer.files.length)load(e.dataTransfer.files[0])}
load(null)
