// Canvas material and lighting passes. Coordinates are in the 540 x 960 stage.
// Generate small, tileable surface maps once. Never randomise them between frames.
function makeMaterials(canvas, c, tags, scale) {
  const on = key => tags.includes(key)
  const layers = new Map()
  const tau = Math.PI * 2
  const {sin,cos,pow} = Math
  const clamp = n => Math.min(1,Math.max(0,n))
  function layer(id,w,h) {
    if(layers.has(id))return layers.get(id)
    let el
    if(typeof document!=='undefined'){
      el=document.createElement('canvas')
      el.width=w;el.height=h
    }else if(canvas.constructor!==Object)el=new canvas.constructor(w,h)
    if(el)layers.set(id,el)
    return el
  }
  const surfaces = new Map()
  function tile(kind) {
    if(surfaces.has(kind))return surfaces.get(kind)
    const n=128, wood=kind==='wood', textile=kind==='cloth'
    const el=layer(kind,n,n)
    if(!el)return null
    const ctx=el.getContext('2d'), pixels=ctx.createImageData(n,n)
    const height=new Float32Array(n*n), rough=new Float32Array(n*n)
    for(let j=0;j<n;j++)for(let i=0;i<n;i++){
      const x=i*tau/n,y=j*tau/n,k=j*n+i
      const grain=sin(16*y+2*sin(x)+1.4*sin(2*x+sin(y)))+.44*cos(39*y+2*sin(3*x))
      const weave=cos(32*x)*sin(32*y)+.25*sin(16*x+16*y)
      const fleck=sin(i*113+j*41+cos(i*71+j*11)*227)
      height[k]=.22*fleck+(wood?grain:textile?weave:.48*sin(7*x+3*y)*cos(11*y-2*x))
      rough[k]=on('roughness')?clamp((wood?.42:textile?.69:.57)+.22*sin(2*x+sin(y))+.15*height[k]):.58
    }
    for(let j=0;j<n;j++)for(let i=0;i<n;i++){
      const k=j*n+i,r=rough[k]
      const dx=on('normal')?(height[j*n+(i+1)%n]-height[j*n+(i+n-1)%n])*.19:0
      const dy=on('normal')?(height[((j+1)%n)*n+i]-height[((j+n-1)%n)*n+i])*.19:0
      const z=1/Math.hypot(dx,dy,1)
      const diffuse=(.46*dx+.64*dy+.61)*z
      const specular=pow(clamp((.21*dx+.26*dy+.94)*z),5+44*(1-r))*(1-r)
      const v=(on('texture')?height[k]*.088:0)+.48*(diffuse-.61)+.48*specular-.045
      pixels.data.set(v>=0?[255,232,182,Math.min(68,222*v)]:[41,12,35,Math.min(66,-232*v)],4*k)
    }
    ctx.putImageData(pixels,0,0)
    const pattern=c.createPattern(el,'repeat')
    surfaces.set(kind,pattern)
    return pattern
  }
  function surface(kind,x,y,w,h,strength=1) {
    if(!on('texture')&&!on('normal')&&!on('roughness'))return
    const pattern=tile(kind)
    if(!pattern)return
    c.save();c.globalAlpha*=strength;c.fillStyle=pattern;c.fillRect(x,y,w,h);c.restore()
  }
  function glow(x,y,rx,ry,color,clear) {
    c.save();c.translate(x,y);c.scale(rx,ry)
    const g=c.createRadialGradient(0,0,0,0,0,1)
    if(g){
      g.addColorStop(0,color);g.addColorStop(1,clear)
      c.fillStyle=g;c.fillRect(-1,-1,2,2)
    }
    c.restore()
  }
  function occlusion(x,y,w,h) {
    if(on('ao'))glow(x,y,w,h,'#200e289b','#230d2600')
  }
  function bloom(x,y,r,night=false) {
    if(!on('bloom'))return
    c.save();c.globalCompositeOperation='screen'
    glow(x,y,r,r,night?'#9dcaff96':'#ffc15ea6','#f8841600')
    glow(x,y,r*.36,r*.36,'#fff3cdd0','#fff2bc00')
    c.restore()
  }
  const indoor=s=>['library','home','workshop','lab','classroom'].includes(s)
  const wet=s=>['river','coast','farmrain'].includes(s)
  let fromLeft=true, cool=false
  function environment(scene,t,x,dark){
    fromLeft=indoor(scene)||(!scene.startsWith('farm')&&scene!=='night'&&x<270);cool=dark
    if(indoor(scene)){
      c.save()
      if(scene==='library'){
        c.beginPath();c.rect(-60,531,680,510);c.ellipse(265,661,234,62,0,0,tau);c.clip('evenodd')
      }
      surface('wood',-60,531,680,510,.74);c.restore()
      if(scene==='library'){
        for(const x of [228,494])surface('wood',x,95,15,411,.7)
        for(let k=0;k<4;k++)surface('wood',234,198+k*94,268,10,.7)
        c.save();c.beginPath();c.ellipse(265,661,233,61,0,0,tau);c.clip()
        surface('cloth',30,598,475,124,.7);c.restore()
        for(let k=0;k<4;k++)occlusion(365,123+k*94,160,18)
        occlusion(368,515,190,27)
      }
      occlusion(117,400,128,20)
    }else if(scene!=='space'){
      surface('paper',-40,0,620,950,.5)
      if(!wet(scene))occlusion(270,522,315,28)
    }
    if(scene!=='space'&&scene!=='farmrain'){
      const sx=indoor(scene)?116:scene.startsWith('farm')?435:scene==='night'?390:x
      const sy=indoor(scene)?205:178
      if(indoor(scene)||scene==='night'||scene.startsWith('farm'))bloom(sx,sy,105,dark)
      if(scene==='night')for(const wx of [136,405])bloom(wx,423,83)
      if(on('shafts')){
        c.save();c.globalCompositeOperation='screen';c.translate(sx,sy)
        c.rotate((sx<270?-.53:.53)+.014*sin(t*.72))
        for(let j=-2;j<=2;j++){
          c.save();c.rotate(j*.105)
          const beam=c.createLinearGradient(-64,0,64,0)
          for(const [at,a] of [[0,0],[.3,.045],[.5,.145],[.7,.054],[1,0]])
            beam.addColorStop(at,'rgba('+(dark?'146,191,255':'255,214,128')+','+a+')')
          c.fillStyle=beam
          for(let i=0;i<22;i++){
            c.globalAlpha=(1-i/22)*(.79+.15*sin(t*.65+j))
            c.fillRect(-64,i*23,128,23)
          }
          c.restore()
        }
        c.restore()
      }
    }
    if(on('key')){
      const g=c.createLinearGradient(fromLeft?0:540,130,fromLeft?540:0,620)
      g.addColorStop(0,dark?'#8eadff26':'#ffcb682f')
      g.addColorStop(.47,'#77184d00');g.addColorStop(1,'#20193864')
      c.fillStyle=g;c.fillRect(-60,-70,670,1140)
    }
  }
  function cloth(){
    c.save();c.beginPath();c.roundRect(-46,-169,92,88,23);c.clip()
    surface('cloth',-48,-171,96,94,1)
    if(on('key')){
      const g=c.createLinearGradient(-46,0,46,0)
      for(const [k,col] of [[0,'#270e3b63'],[.25,'#1c0a3200'],[.43,'#ffe8aa3b'],[.75,'#24133411'],[1,'#22103477']])g.addColorStop(k,col)
      c.fillStyle=g;c.fillRect(-48,-172,96,100)
    }
    occlusion(6,-158,59,31);c.restore()
  }
  function face(style,dir){
    const w=style.faceWidth,h=style.faceHeight,side=(fromLeft?-1:1)*dir
    c.save();c.beginPath();c.ellipse(0,0,w,h,0,0,tau);c.clip()
    if(on('key')){
      const g=c.createRadialGradient(.46*w*side,-.35*h,5,.36*w*side,-.30*h,1.38*w)
      if(g){
        g.addColorStop(0,cool?'#cde3ff60':'#ffeab584')
        g.addColorStop(.55,'#ffcb6b05');g.addColorStop(.83,'#75213a31');g.addColorStop(1,'#401a3644')
        c.fillStyle=g;c.fillRect(-w,-h,w*2,h*2)
      }
    }
    if(on('scatter')){
      for(const j of [-1,1])glow(j*w*.69,h*.38,30,23,'#ff744c6b','#ff663300')
      glow(side*w*.95,2,14,h*.87,'#ffae69a9','#ff792900')
    }
    occlusion(0,-h*.76,w*1.13,h*.39)
    c.restore()
  }
  function ear(x){
    if(on('scatter'))glow(x,9,12,17,'#ff805baa','#ff754600')
  }
  // Downsample only the environment. Characters, lettering and subtitles stay sharp.
  function focus(close,insert){
    if(!on('dof')||(!close&&!insert))return
    const w=close?155:102,h=Math.round(w*16/9),small=layer('focus'+w,w,h)
    if(!small)return
    const s=small.getContext('2d')
    s.imageSmoothingEnabled=true;s.imageSmoothingQuality='high'
    s.drawImage(canvas,0,0,w,h)
    c.save();c.resetTransform();c.imageSmoothingEnabled=true
    c.filter='blur('+1.45*scale+'px)'
    c.drawImage(small,-4,-4,canvas.width+8,canvas.height+8);c.restore()
  }
  function reflection(scene,t){
    if(!on('reflect')||(!wet(scene)&&!indoor(scene)))return
    const water=wet(scene), line=water?529:530
    const mirror=layer('mirror',270,480)
    if(!mirror)return
    mirror.getContext('2d').drawImage(canvas,0,0,270,480)
    c.save()
    if(water){
      c.beginPath()
      if(scene==='farmrain')c.ellipse(258,617,163,32,0,0,tau)
      else{c.moveTo(0,538);c.lineTo(160,526);c.lineTo(320,570);c.lineTo(540,542);c.lineTo(540,667);c.lineTo(350,637);c.lineTo(96,660);c.lineTo(0,631);c.closePath()}
      c.clip()
    }
    if(scene==='library'){
      c.beginPath();c.rect(-60,530,670,160);c.ellipse(265,661,234,62,0,0,tau);c.clip('evenodd')
    }
    const transform=c.getTransform()
    if(!transform){c.restore();return}
    const source=(transform.d*line+transform.f)/canvas.height*480
    for(let i=0;i<36;i++){
      const drift=water?4*sin(t*2.6+i*1.7)+2*sin(t*3+i*.69):0
      c.globalAlpha=(water?.38:.19)*pow(1-i/36,1.7)
      c.drawImage(mirror,0,source-(i+1)*4,270,4,-8+drift,line+i*4,556,4.1)
    }
    c.restore()
  }
  // A restrained film curve in display space, before any text is drawn.
  const curve=Uint8ClampedArray.from({length:256},(_,v)=>{
    const x=v/255
    return 255*(.017+.966*(.55*x+.45*x*x*(3-2*x)))
  })
  function tone(){
    if(!on('filmic'))return
    const image=c.getImageData(0,0,canvas.width,canvas.height)
    if(!image)return
    const p=image.data
    for(let i=0;i<p.length;i+=4){
      p[i]=curve[p[i]];p[i+1]=curve[p[i+1]];p[i+2]=curve[p[i+2]]
    }
    // Native Canvas can apply the current scale to putImageData. Use pixel coordinates.
    c.save();c.resetTransform();c.putImageData(image,0,0);c.restore()
  }
  return {surface,face,ear,cloth,occlusion,bloom,environment,focus,reflection,tone}
}
if(typeof module!=='undefined')module.exports=makeMaterials
