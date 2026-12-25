const test=require('node:test')
const assert=require('node:assert/strict')
const {audit,demo,tc,csv}=require('./review')
test('planted flags in demo',()=>assert.deepEqual(audit(demo()).map(x=>x.type),
 ['Picture gap','Short cut','Mixed FPS','Source reuse','Audio gap','Missing file']))
test('overlay covers single frame hole',()=>{
 const d=demo()
 d.clips.push({...d.clips[0],track:'V3',start:d.start+90,end:d.start+91})
 assert.ok(!audit(d).some(x=>x.type==='Picture gap'))
})
test('audio holes and trailing video holes',()=>{
 const d=demo()
 d.end+=5
 assert.deepEqual(audit(d).filter(x=>x.type.endsWith('gap')).map(x=>x.end-x.start),[1,5,5,5])
})
test('short threshold is exclusive',()=>assert.ok(!audit(demo(),5).some(x=>x.type==='Short cut')))
test('adjacent source ranges are distinct',()=>{
 const d=demo()
 d.clips[4].first=190
 assert.ok(!audit(d).some(x=>x.type==='Source reuse'))
})
test('unknown media and nested same-track overlaps',()=>{
 const d=demo()
 d.clips.push({...d.clips[0],start:d.start+1,end:d.start+5,state:'unknown'})
 const r=audit(d)
 assert.equal(r.find(x=>x.type==='Overlap').end,d.start+5)
 assert.ok(r.some(x=>x.type==='Unverified'))
})
test('offset timecode and midnight wrap',()=>{
 const d=demo()
 assert.equal(tc(d,d.start+90),'01:00:03:18')
 d.timecode='23:59:59:23'
 assert.equal(tc(d,d.start+1),'00:00:00:00')
})
test('drop-frame rollover and tenth minute exceptions',()=>{
 const d=demo()
 for(const [fps,n] of [[29.97,30],[59.94,60]]){
  d.fps=fps
  d.timecode='00:00:00;00'
  assert.equal(tc(d,d.start+n*60),'00:01:00;0'+n/15)
  assert.equal(tc(d,d.start+n*600-9*n/15),'00:10:00;00')
  d.timecode='01:00:59;'+(n-1)
  assert.equal(tc(d,d.start+1),'01:01:00;0'+n/15)
 }
})
test('reject malformed snapshots',()=>{
 for(const change of [{start:NaN},{fps:0},{timecode:'00:00:01;00'},{clips:[{}]},{markers:[{}]}])assert.throws(()=>audit({...demo(),...change}))
})
test('export escapes names and formulas',()=>assert.equal(csv([['=2','a"b']]),'"\'=2","a""b"'))
test('long edit retains all one-frame gaps',()=>{
 const d=demo()
 d.clips=Array.from({length:5000},(_,i)=>({...d.clips[0],start:d.start+i*25,end:d.start+i*25+24,source:i}))
 d.end=d.clips.at(-1).end
 assert.equal(audit(d).filter(x=>x.type==='Picture gap').length,4999)
})

test('generated titles stay in coverage without file warnings',()=>{
 const d=demo()
 d.clips.push({track:'V2',name:'Text+',state:'generated',start:d.start+90,end:d.start+91})
 const result=audit(d)
 assert.ok(!result.some(r=>r.type==='Picture gap'))
 assert.deepEqual(result.filter(r=>r.name==='Text+').map(r=>r.type),['Short cut'])
 assert.equal(result.filter(r=>r.type==='Missing file').length,1)
})
