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
