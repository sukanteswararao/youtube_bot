const fs=require('node:fs')
const {createCanvas,GlobalFonts}=require('@napi-rs/canvas')
const [file,still,idx='0',fraction='.5']=process.argv.slice(2)
const s=JSON.parse(fs.readFileSync(file,'utf8'))
const font=['Noto Sans Telugu','Nirmala UI','Gautami'].find(f=>GlobalFonts.has(f))
if(!font)throw Error('Install Noto Sans Telugu')
const canvas=createCanvas(still?540:1080,still?960:1920)
const draw=require('./stage.js')(canvas,s,font)
const total=s.rows.reduce((n,r)=>n+r.frames,0)
let offset=0
for(const [i,r] of s.rows.entries()){
  if(still && i!==Number(idx))continue
  for(let j=0;j<r.frames;j++){
    let u=still?Number(fraction):j/r.frames
    const cap=r.caps.find(x=>u<x.end)||r.caps.at(-1)
    draw(r.line,still?1.8:(offset+j)/s.fps,u,still?.6:r.levels[j],cap.text,i)
    if(still){fs.writeFileSync(still,canvas.toBuffer('image/png'));break}
    const buf=canvas.toBuffer('image/jpeg',94)
    for(let k=0;k<buf.length;)k+=fs.writeSync(1,buf,k,buf.length-k)
  }
  offset+=r.frames
}
