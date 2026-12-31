const {test}=require('node:test')
const assert=require('node:assert/strict')
const makeStage=require('./stage.js')
const {castFor,motionFor}=makeStage
const sample=require('./examples/village_farmer.json')
const farmRows=sample.parts[0].lines
const story={title:sample.title,kind:'special',part:1,cast_context:{farm:true,f_child:true,m_child:false,m_elder:false,f_elder:false},rows:farmRows.map(line=>({line}))}

test('distinct stories get distinct, deterministic casts',()=>{
  const first=castFor(story), second=castFor({...story,title:'పల్లె ధైర్యం'})
  assert.deepEqual(first,castFor(story))
  for(const g of ['m','f']){
    const visible=p=>[p.skin,p.hair,p.faceHeight,p.faceWidth,p.hairStyle,p.headwear,p.outfit,p.dress,p.trim]
    assert.notDeepEqual(visible(first[g]),visible(second[g]))
    assert.equal(first[g].id,castFor(story)[g].id)
  }
})
test('serial identity stays consistent while outfits change per episode',()=>{
  const a=castFor({...story,kind:'village',part:1})
  const b=castFor({...story,kind:'village',part:2,rows:[]})
  for(const g of ['m','f']){
    for(const key of ['id','skin','hair','faceWidth','faceHeight','headwear','hairStyle','outfit','old','child','build','height','eyeSize'])assert.equal(a[g][key],b[g][key])
    assert.notEqual(a[g].dress,b[g].dress)
  }
})
test('farmer moments get distinct actions and narration focuses the right character',()=>{
  assert.deepEqual(farmRows.map(motionFor).map(p=>p.action),['survey','seed','share','water','sow','rain','harvest','celebrate'])
  assert.equal(motionFor(farmRows[3]).focus,'f')
  assert.equal(motionFor(['market','n','face','shock','']).action,'surprise')
  assert.equal(motionFor(['village','n','wide','calm','నడిచి వచ్చాడు']).action,'walk')
  const cast=castFor(story);assert.equal(cast.f.child,true);assert.equal(cast.m.child,false);assert.ok(cast.f.height<cast.m.height)
})
test('all farmer moments and dialogue render in wide and close-up frames',()=>{
  const noop=()=>{}, grad={addColorStop:noop}
  const ctx=new Proxy({createLinearGradient:()=>grad,measureText:s=>({width:s.length*12})},
    {get:(obj,key)=>obj[key]??noop})
  const draw=makeStage({width:1080,getContext:()=>ctx},story,'Noto Sans Telugu')
  for(const [i,row] of farmRows.entries())for(const shot of ['wide','face'])for(const u of [0,.25,.63,.99]){
    const r=[...row];r[2]=shot
    assert.doesNotThrow(()=>draw(r,i*6+u*5,u,.6,'తెలుగు కథ',i))
  }
  for(const shot of ['bell','lamp','book','letter','key'])assert.doesNotThrow(()=>draw(['night','f',shot,'shock','తెలుగు కథ'],3,.5,.6,'తెలుగు కథ',0))
})

test('story-specific action planner adds real gestures and memories',()=>{
  const cases=[
    ['classroom','f','wide','calm','పుస్తకం చదివింది','read'],
    ['city','n','wide','shock','పరిగెత్తి వచ్చింది','run'],
    ['home','m','wide','smile','పిల్లికి నీళ్లు ఇచ్చాడు','cat'],
    ['history','n','wide','calm','గతంలో ఇలా జరిగింది','memory'],
    ['space','n','face','calm','అటువైపు చూసింది','point'],
    ['market','f','wide','calm','అందించింది','give'],
    ['home','f','wide','calm','తలుపు తెరిచింది','reach'],
    ['river','n','wide','calm','కూర్చుంది','kneel'],
  ]
  for(const [i,r] of cases.entries())assert.equal(motionFor(r.slice(0,5),i).action,r[5])
})
test('new city, historical, interior and nature scenes animate safely',()=>{
  const noop=()=>{}, gradient={addColorStop:noop}
  const ctx=new Proxy({createLinearGradient:()=>gradient,measureText:s=>({width:s.length*12})},{get:(obj,key)=>obj[key]??noop})
  const locations=['home','classroom','library','workshop','lab','city','street','station','stadium','river','coast','mountain','history','temple','space']
  const text=['పిల్లి దగ్గరకు పరుగున వచ్చింది','చదివింది','పరిగెత్తి వచ్చింది','అందించాడు','తలుపు తెరిచింది','గతంలో ఇలా జరిగింది','అటువైపు చూపించాడు','కూర్చుంది']
  const rows=locations.map((scene,i)=>[scene,i%2?'f':'n',i%3?'wide':'face','calm',text[i%text.length]])
  const draw=makeStage({width:1080,getContext:()=>ctx},{title:'కొత్త కథ',kind:'special',part:1,rows:rows.map(line=>({line}))},'Noto Sans Telugu')
  for(const [i,r] of rows.entries())for(const u of [0,.25,.66,.99])assert.doesNotThrow(()=>draw(r,i*5+u*4,u,.7,'తెలుగు కథ',i))
})

test('material and lighting controls each change a rendered frame',()=>{
  let createCanvas
  try {({createCanvas}=require('@napi-rs/canvas'))}
  catch(err){if(err.code==='MODULE_NOT_FOUND')return;throw err}
  const style=["texture","roughness","normal","ao","key","scatter","bloom","reflect","shafts","dof","filmic"]
  const line=['library','m','face','smile','తాతయ్య']
  function frame(tags, row=line){
    const canvas=createCanvas(270,480)
    const draw=makeStage(canvas,{...story,style:tags},'Noto Sans Telugu')
    draw(row,1.8,.5,.6,'',0)
    return canvas.toBuffer('image/png')
  }
  for(const key of style){
    const row=key==='reflect'?['river','n','wide','smile','నీరు']:line
    assert.ok(!frame(style,row).equals(frame(style.filter(x=>x!==key),row)),key)
  }
  assert.ok(frame(style).equals(frame(style)),'same time and camera must be deterministic')
})

test('tone mapping preserves frame coordinates at preview and production scales',()=>{
  let createCanvas
  try {({createCanvas}=require('@napi-rs/canvas'))}
  catch(err){if(err.code==='MODULE_NOT_FOUND')return;throw err}
  for(const scale of [.8,2]){
    const canvas=createCanvas(540*scale,960*scale)
    const c=canvas.getContext('2d')
    const fx=require('./materials.js')(canvas,c,['filmic'],scale)
    c.scale(scale,scale)
    c.fillStyle='#182333';c.fillRect(0,0,540,960)
    c.fillStyle='#feb840';c.fillRect(285,405,45,60)
    fx.tone()
    const red=(x,y)=>c.getImageData(x*scale,y*scale,1,1).data[0]
    assert.ok(red(306,433)>220 && red(250,410)<40 && red(387,500)<40)
    assert.ok(Math.abs(c.getTransform().a-scale)<.0001)
  }
})
