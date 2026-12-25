'use strict'
const rates=[23.976,24,25,29.97,30,47.952,48,50,59.94,60,96,100,119.88,120]
function check(d){
  const int=Number.isSafeInteger
  if(d?.version!==1||!rates.includes(d.fps)||typeof d.title!=='string'||
    !int(d.start)||!int(d.end)||d.end<=d.start||!Array.isArray(d.clips)||
    !Array.isArray(d.markers)||!/^\d\d:\d\d:\d\d[:;]\d{2,3}$/.test(d.timecode))
    throw Error('Choose a CutLedger JSON snapshot with a supported rate and nonempty timeline.')
  const [h,m,s,f]=d.timecode.split(/[:;]/).map(Number)
  const drop=d.timecode.includes(';')
  if(h>23||m>59||s>59||f>=Math.round(d.fps)||drop&&(![29.97,59.94,119.88].includes(d.fps)||m%10&&s===0&&f<Math.round(d.fps)/15))
    throw Error('Invalid timeline start timecode.')
  for(const c of d.clips){
    if(!/^[AV][1-9]\d*$/.test(c.track)||typeof c.name!=='string'||
      !int(c.start)||!int(c.end)||c.end<=c.start||c.start<d.start||c.end>d.end||
      !['unknown','present','missing','generated'].includes(c.state)||
      (c.source!=null&&!int(c.source))||[c.first,c.out].some(x=>x!=null&&!int(x))||
      (c.rate!=null&&!(Number.isFinite(c.rate)&&c.rate>0))) throw Error('Invalid clip or timeline bounds.')
  }
  for(const m of d.markers)if(!int(m.offset)||typeof m.name!=='string'||typeof m.note!=='string') throw Error('Invalid marker.')
  return d
}
function tc(d,frame){
  const n=Math.round(d.fps), skip=d.timecode.includes(';')?n/15:0
  const [h,m,s,f]=d.timecode.split(/[:;]/).map(Number), minutes=h*60+m
  let count=(minutes*60+s)*n+f-skip*(minutes-Math.floor(minutes/10))+frame-d.start
  const ten=n*600-skip*9, day=ten*144
  count=((count%day)+day)%day
  if(skip) count+=skip*(9*Math.floor(count/ten)+Math.max(0,Math.floor((count%ten-skip)/(n*60-skip))))
  const pad=x=>String(Math.floor(x)).padStart(2,'0')
  return [count/(3600*n),count/(60*n)%60,count/n%60].map(pad).join(':')+(skip?';':':')+pad(count%n)
}
function audit(d,limit=12){
  check(d)
  const findings=[], sources=new Map(), tracks=new Map()
  const add=(type,c,detail,start=c.start,end=c.end)=>findings.push({type,track:c.track,name:c.name,start,end,detail})
  const sorted=[...d.clips].sort((a,b)=>a.start-b.start)
  for(const c of sorted){
    const prev=tracks.get(c.track)
    if(prev&&prev.end>c.start)add('Overlap',c,'Also on this track • '+prev.name,c.start,Math.min(prev.end,c.end))
    if(!prev||prev.end<c.end)tracks.set(c.track,c)
    if(c.state==='missing')add('Missing file',c,'Check the drive and original path before relinking.')
    if(c.state==='unknown')add('Unverified',c,'No file check available. Inspect nested clips or generators manually.')
    if(c.track[0]!=='V')continue
    if(c.end-c.start<limit)add('Short cut',c,'Check for a flash frame or an intentional insert.')
    if(c.rate&&Math.abs(c.rate-d.fps)>.01)add('Mixed FPS',c,c.rate+' fps source on '+d.fps+' fps timeline. Check motion cadence.')
    if(c.source==null||c.first==null||c.out==null||c.out<=c.first||!c.rate)continue
    const key=c.source+'/'+c.rate
    if(!sources.has(key))sources.set(key,[])
    sources.get(key).push(c)
  }
  for(const group of sources.values()){
    let far
    for(const c of group.sort((a,b)=>a.first-b.first||a.start-b.start)){
      if(far&&c.first<far.out){
        const [early,late]=far.start<=c.start?[far,c]:[c,far]
        add('Source reuse',late,'Shares source frames '+c.first+'–'+(Math.min(c.out,far.out)-1)+' with '+early.track+' at '+tc(d,early.start)+'.')
      }
      if(!far||far.out<c.out)far=c
    }
  }
  for(const kind of ['V','A']){
    let edge=d.start
    const label=kind==='V'?'Picture gap':'Audio gap'
    function gap(to){
      if(to>edge)add(label,{track:kind+'*',name:'No '+(kind==='V'?'video':'audio')+' item'},'Check all tracks at this position. Empty space may be intentional.',edge,to)
    }
    for(const c of sorted)if(c.track[0]===kind){gap(c.start);edge=Math.max(edge,c.end)}
    gap(d.end)
  }
  return findings.sort((a,b)=>a.start-b.start)
}
function csv(rows){
  return rows.map(row=>row.map(x=>{
    const s=String(x??'')
    return '"'+(/^\s*[=+@-]/.test(s)?"'":'')+s.replaceAll('"','""')+'"'
  }).join(',')).join('\r\n')
}
function demo(){
  const d={version:1,title:'After hours',start:86400,end:86880,timecode:'01:00:00:00',fps:24,clips:[],markers:[
    {offset:0,name:'Opening',note:'Check title safe area on mobile.'},
    {offset:150,name:'Music cue',note:'Land the cut on the snare.'},
    {offset:353,name:'Final pass',note:'Check the last shot before delivery.'}]}
  function clip(track,name,start,end,source,first=0,state='present',rate=24){
    d.clips.push({track,name,start:d.start+start,end:d.start+end,source,first,out:first+end-start,state,rate})
  }
  clip('V1','Station.mov',0,90,1,100)
  clip('V1','Train.mov',91,150,2)
  clip('V1','Neon.mov',150,155,3)
  clip('V1','Platform.mov',155,248,4)
  clip('V1','Station.mov',248,320,1,165)
  clip('V1','Window.mov',320,408,5,0,'missing')
  clip('V1','Skyline.mov',408,480,6)
  clip('V2','City lights.mp4',175,231,7,0,'present',30)
  clip('V2','Reflection.mov',382,420,8)
  clip('A1','Night train.wav',0,268,9)
  clip('A1','Night train.wav',273,480,9,273)
  clip('A2','Ambience.wav',0,215,10)
  return d
}
if(typeof module!=='undefined')module.exports={check,tc,audit,csv,demo}
