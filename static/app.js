const $=id=>document.getElementById(id)
const key=localStorage.reframe ||= crypto.randomUUID()
async function api(route,body){
 const r=await fetch('/api/'+route,{headers:{'X-Project-Key':key,'Content-Type':'application/json'},...(body?{method:'POST',body:JSON.stringify(body)}:{})})
 if(!r.ok)throw Error('Проверьте параметры и подключение к серверу.')
 return r.json()
}
function el(parent,tag,text,fn){
 const n=document.createElement(tag);n.textContent=text
 if(fn)n.onclick=fn
 parent.append(n);return n
}
async function init(){
 const {stories,genres,angles,moods,frames}=await api('config')
 const gs=Object.keys(genres)
 let story='street',i=1
 function render(){
  const g=gs[i],s=stories[story],src='frames/'+story+'-'+g
  $('shot').src=src+'.png';$('shot').alt=s[1]
  $('index').textContent='СЦЕНА 0'+(Object.keys(stories).indexOf(story)+1)+'   /   '+genres[g][0].toUpperCase()
  $('title').textContent=s[0];$('synopsis').textContent=s[1]
  $('caption').textContent=frames.find(a=>a[0]=='static/'+src)[1]
  Array.from($('stories').children).forEach(b=>b.classList.toggle('on',b.textContent==s[0]))
  $('strip').replaceChildren()
  gs.forEach((k,j)=>{
   const b=el($('strip'),'button','',()=>{i=j;render()})
   b.classList.toggle('on',i==j)
   el(b,'img','').src='frames/'+story+'-'+k+'.png'
   el(b,'span',genres[k][0])
  })
 }
 for(const k in stories)el($('stories'),'button',stories[k][0],()=>{story=k;render()})
 $('prev').onclick=()=>{i=(i+5)%6;render()}
 $('next').onclick=()=>{i=(i+1)%6;render()}
 $('compare').onclick=()=>{
  $('original').src='/reference/'+story;$('version').src=$('shot').src
  $('result').textContent=genres[gs[i]][0];document.querySelector('dialog').showModal()
 }
 $('close').onclick=()=>document.querySelector('dialog').close()
 function show(page){
  document.querySelectorAll('section').forEach(s=>s.hidden=s.id!==page)
  document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.page===page))
  if(page==='history')historyList()
  window.scrollTo(0,0)
 }
 document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>show(b.dataset.page))
 angles.forEach(x=>el($('angle'),'option',x));moods.forEach(x=>el($('mood'),'option',x))
 gs.forEach(g=>{
  const l=el($('choices'),'label',''),c=el(l,'input','')
  c.type='checkbox';c.value=g;c.checked=true;el(l,'span',genres[g][0])
 })
 function populate(d){
  for(const k of ['scene','fixed','angle','mood'])$(k).value=d[k]
  document.querySelectorAll('input').forEach(c=>c.checked=d.genres.includes(c.value))
 }
 $('use').onclick=()=>{
  populate({scene:stories[story][1],fixed:stories[story][2],angle:angles[0],mood:moods[0],genres:[gs[i]]})
  $('out').textContent='Можно изменить сюжет или добавить другие жанры.';show('studio')
 }
 function draw(results){
  $('out').replaceChildren()
  for(const [g,s] of Object.entries(results)){
   const box=el($('out'),'div',''),head=el(box,'div','');head.className='row'
   el(head,'b',genres[g][0])
   const b=el(head,'button','Копировать',async()=>{
    try{await navigator.clipboard.writeText(s);b.textContent='Скопировано'}catch{b.textContent='Выделите текст вручную'}
   })
   el(box,'p',s)
  }
 }
 $('editor').onsubmit=async e=>{
  e.preventDefault()
  const data={genres:Array.from(document.querySelectorAll('input:checked'),c=>c.value)}
  for(const k of ['scene','fixed','angle','mood'])data[k]=$(k).value
  if(!data.genres.length){$('out').textContent='Выберите хотя бы один жанр.';return}
  try{draw(await api('generate',data));if(innerWidth<800)$('out').scrollIntoView()}catch(err){$('out').textContent=err.message}
 }
 async function historyList(){
  const rows=await api('history');$('log').textContent=rows.length?'':'Здесь появятся проекты из мастерской.'
  for(const r of rows){
   const box=el($('log'),'article','')
   el(box,'small',r.date+' UTC');el(box,'p',r.data.scene)
   el(box,'button','Открыть',()=>{populate(r.data);draw(r.prompts);show('studio')})
   el(box,'button','Удалить',async()=>{if(confirm('Удалить эту запись?')){await api('delete',{id:r.id});historyList()}})
  }
 }
 render()
}
init().catch(()=>{$('title').textContent='Перезапустите сервер и обновите страницу'})
