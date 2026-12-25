'use strict'
const $=id=>document.getElementById(id)
let d, view, findings, output, done
function append(parent,tag,text=''){
  const el=document.createElement(tag)
  el.textContent=text
  parent.append(el)
  return el
}
const key=r=>JSON.stringify([r.type,r.track,r.start,r.end,r.name,r.detail])
const tabs={issues:'Review',cuts:'Clips',notes:'Markers'}
function renderMap(){
  $('map').replaceChildren()
  const lanes=new Map()
  for(const clip of d.clips){
    if(!lanes.has(clip.track))lanes.set(clip.track,[])
    lanes.get(clip.track).push(clip)
  }
  for(const track of [...lanes.keys()].sort((a,b)=>b[0].localeCompare(a[0])||(a[0]==='V'?-1:1)*(Number(a.slice(1))-Number(b.slice(1))))){
    const lane=append($('map'),'div')
    lane.className='lane'
    append(lane,'small',track)
    const rail=append(lane,'div')
    rail.className='rail'
    for(const c of lanes.get(track)){
      const b=append(rail,'button',c.name)
      b.className='block '+(c.state==='missing'?'missing':track[0]==='A'?'audio':'')
      const width=(c.end-c.start)/(d.end-d.start)*100
      b.style.width=width+'%'
      if(width<5)b.style.padding='0'
      b.style.left=100*(c.start-d.start)/(d.end-d.start)+'%'
      b.title=track+' · '+c.name+' · '+tc(d,c.start)+' → '+tc(d,c.end)+' · '+(c.end-c.start)+' frames'
      b.onclick=()=>$('hint').textContent=b.title
    }
  }
}
function show(next){
  view=next
  $('search').value=''
  $('todo').checked=false
  $('threshold').hidden=$('pending').hidden=view!=='issues'
  $('filter').hidden=view==='notes'
  $('filter').replaceChildren(new Option(view==='issues'?'All checks':'All tracks',''))
  const choices=view==='issues'?findings.map(r=>r.type):d.clips.map(r=>r.track)
  for(const s of [...new Set(choices)].sort())$('filter').add(new Option(s,s))
  for(const [id,label] of Object.entries(tabs)){
    $(id).setAttribute('aria-pressed',String(view===id))
    $(id).textContent=label+'  '+({issues:findings.length,cuts:d.clips.length,notes:d.markers.length})[id]
  }
  draw()
}
function draw(){
  const query=$('search').value.trim().toLowerCase(), filter=$('filter').value
  const columns={
    issues:['Reviewed','Check','Track','Timeline in','Frames','Item','What to inspect'],
    cuts:['Track','Clip','Timeline in','Timeline out','Frames','Source in (fr)','Source out (fr)','Source FPS','File'],
    notes:['Timeline','Marker','Note','Range']
  }[view]
  $('head').replaceChildren()
  const header=append($('head'),'tr')
  for(const col of columns)append(header,'th',col)
  $('body').replaceChildren()
  output=[columns]
  let count=0
  const data=view==='issues'?findings:view==='cuts'?[...d.clips].sort((a,b)=>a.start-b.start):[...d.markers].sort((a,b)=>a.offset-b.offset)
  for(const r of data){
    const checked=done.has(key(r))
    if(filter&&filter!==(view==='cuts'?r.track:r.type)||$('todo').checked&&checked)continue
    const cells=view==='issues'?[checked?'Yes':'No',r.type,r.track,tc(d,r.start),r.end-r.start,r.name,r.detail]:
      view==='cuts'?[r.track,r.name,tc(d,r.start),tc(d,r.end),r.end-r.start,r.first,r.out,r.rate,r.state]:
      [tc(d,d.start+r.offset),r.name,r.note,r.offset<0||d.start+r.offset>=d.end?'Outside timeline':'Inside']
    if(!cells.join(' ').toLowerCase().includes(query))continue
    output.push(cells)
    count++
    const tr=append($('body'),'tr')
    if(checked)tr.className='done'
    cells.forEach((value,i)=>{
      const td=append(tr,'td')
      if(columns[i]==='Reviewed'){
        const input=append(td,'input')
        input.type='checkbox'
        input.checked=checked
        input.setAttribute('aria-label','Reviewed '+r.type+' at '+tc(d,r.start))
        input.onchange=()=>{if(input.checked)done.add(key(r));else done.delete(key(r));draw()}
      }else if(columns[i].startsWith('Timeline')){
        const btn=append(td,'button',value)
        btn.className='time'
        btn.onclick=async()=>{
          try{await navigator.clipboard.writeText(value);$('hint').textContent='Copied '+value}
          catch{$('hint').textContent='Copy manually • '+value}
        }
      }else{
        td.textContent=value??'—'
        if(['Missing file','Picture gap','Outside timeline','missing'].includes(value))td.className='warn'
      }
    })
  }
  $('count').textContent=count+' shown'+(view==='issues'?' · '+findings.filter(r=>done.has(key(r))).length+' reviewed':'')
  $('empty').textContent=count?'':data.length?'No matches. Change your filters.':view==='issues'?'No flags from these checks. Still review picture and sound before delivery.':'No entries in this snapshot.'
  $('export').disabled=!count
}
function load(snapshot,isDemo=false){
  const result=audit(snapshot,Number($('limit').value))
  d=snapshot
  done=new Set()
  findings=result
  $('error').textContent=''
  $('mode').textContent=isDemo?'DEMO  /  SYNTHETIC EDIT':'LOCAL SNAPSHOT  /  READ ONLY'
  $('title').textContent=d.title
  $('meta').textContent=d.fps+' fps   ·   '+tc(d,d.start)+' → '+tc(d,d.end)+'   ·   '+((d.end-d.start)/d.fps).toFixed(2)+' s'
  $('hint').textContent='Select a clip to inspect its timing'
  renderMap()
  show('issues')
}
async function read(file){
  if(!file)return
  try{
    if(file.size>10000000)throw Error('Snapshot exceeds 10 MB.')
    if(/\.edl$/i.test(file.name))throw Error('Open this file using EDL inspector above.')
    load(JSON.parse(await file.text()))
  }catch(e){$('error').textContent='Previous view retained. '+(e instanceof SyntaxError?'Invalid JSON file.':e.message)}
}
for(const id of Object.keys(tabs))$(id).onclick=()=>show(id)
for(const id of ['filter','search','todo'])$(id).oninput=draw
$('limit').onchange=()=>{
  $('limit').value=Math.max(1,Math.min(999,Math.floor(Number($('limit').value)||12)))
  findings=audit(d,Number($('limit').value))
  show('issues')
}
$('open').onclick=()=>$('file').click()
$('file').onchange=e=>{read(e.target.files[0]);e.target.value=''}
document.ondragover=e=>e.preventDefault()
document.ondrop=e=>{e.preventDefault();read(e.dataTransfer.files[0])}
$('demo').onclick=()=>load(demo(),true)
$('export').onclick=()=>{
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob(['\ufeff',csv(output)],{type:'text/csv;charset=utf-8'}))
  a.download='cutledger-'+view+'.csv'
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),10000)
}
load(demo(),true)
