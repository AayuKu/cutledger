const test = require('node:test')
const assert = require('node:assert/strict')
const html = require('node:fs').readFileSync(__dirname+'/edl.html','utf8')
const core = html.match(/<script id="core">([\s\S]*?)<\/script>/)[1]
const {sample,parseEDL,frames,csvText} = require('node:vm').runInNewContext(core+'\n;({sample,parseEDL,frames,csvText})')
const cut='001 AX V C 00:00:00:00 00:00:01:00 01:00:00:00 01:00:01:00'
test('demo has six cuts, two short and 264 frames total',()=>{
  const {rows,warnings}=parseEDL(sample,24)
  assert.equal(warnings.length,0)
  assert.equal(rows.length,6)
  assert.equal(rows.filter(r=>r.length<12).length,2)
  assert.equal(rows.reduce((n,r)=>n+r.length,0),264)
})
test('source and record timecodes stay distinct',()=>{
  const row=parseEDL(cut+'\r\n* FROM CLIP NAME: A 1.mov',25).rows[0]
  assert.equal(row.clip,'A 1.mov')
  assert.equal(row.times[0],'00:00:00:00')
  assert.equal(row.start,90000)
  assert.equal(row.length,25)
})
test('drop frame minute and tenth minute',()=>{
  assert.equal(frames('00:01:00;02',29.97,true),1800)
  assert.equal(frames('00:10:00;00',29.97,true),17982)
  assert.equal(frames('00:01:00;04',59.94,true),3600)
  assert.throws(()=>frames('00:01:00;01',29.97,true))
  assert.throws(()=>parseEDL('FCM: DROP FRAME\n'+cut,24))
})
test('audio skipped, transitions and impossible frames reported',()=>{
  const result=parseEDL([cut,cut.replace(' V ',' AA '),cut.replace(' C ',' D 024 '),cut.replace('00:00:00:00','00:00:00:24')].join('\n'),24)
  assert.equal(result.rows.length,1)
  assert.equal(result.warnings.length,2)
})
test('fractional non-drop uses nominal numbering',()=>{
  assert.equal(parseEDL(cut,23.976).rows[0].length,24)
})
test('motion and duration mismatch get a review flag',()=>{
  assert.equal(parseEDL(cut+'\nM2 AX 48.0 00:00:00:00',24).rows[0].speed,true)
  assert.equal(parseEDL(cut.replace('00:00:01:00','00:00:02:00'),24).rows[0].speed,true)
})
test('CSV quotes commas and neutralizes formula prefixes',()=>{
  const csv=csvText(parseEDL(cut+'\n* FROM CLIP NAME: =x,"y"',24).rows,25)
  assert.ok(csv.includes('"\'=x,""y"""'))
  assert.ok(csv.endsWith('"Short"'))
})
