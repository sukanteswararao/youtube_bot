// Original orthographic 3D scene for the approved egg experiment. No queue or publishing imports.
function buildScene(w,h,buf){
 const {sin,cos,sqrt,max,min,abs,exp,hypot}=Math
 const depth=new Float32Array(w*h)
 const clamp=x=>max(0,min(1,x)),smooth=x=>clamp(x)**2*(3-2*clamp(x))
 const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>x*k)
 const lerp=(a,b,t)=>add(a,mul(sub(b,a),t)),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
 const unit=a=>mul(a,1/max(.0001,hypot(...a))),cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
 const X=[1,0,0],Y=[0,1,0],Z=[0,0,1],axes=[X,Y,Z]
 let S,cx,cy,sp,cp
 const screen=([x,y,z])=>[w/2+S*(x-cx),h/2+S*((cy-y)*cp+(z-90)*sp),z*cp+y*sp]
 const rot=([x,y,z])=>[x,-y*cp+z*sp,z*cp+y*sp]
 function paint(i,c,a){
   let j=i*4,b=1-a
   buf[j]=buf[j]*b+(c>>16)*a;buf[j+1]=buf[j+1]*b+((c>>8)&255)*a;buf[j+2]=buf[j+2]*b+(c&255)*a
 }
 // Intersect rays with oriented ellipsoids. Clip scanlines before lighting the nearest hit.
 function solid(p,rx,ry,rz,col,basis=axes,gloss=.1){
   let [x,y,z]=screen(p),r=max(rx,ry,rz)*S+1
   if(x+r<0||x-r>=w||y+r<0||y-r>=h||min(rx,ry,rz)<.01)return
   const [A,B,C]=basis.map((v,i)=>mul(rot(v),1/[rx,ry,rz][i]))
   const m=(i,j)=>A[i]*A[j]+B[i]*B[j]+C[i]*C[j]
   const aa=m(0,0),ab=m(0,1),ac=m(0,2),bb=m(1,1),bc=m(1,2),cc=m(2,2)
   const qa=aa-ac*ac/cc,qb=ab-ac*bc/cc,qc=bb-bc*bc/cc,det=qc-qb*qb/qa
   if(!(qa>0&&det>0))return
   let ymax=S/sqrt(det)+1
   for(let v=max(0,Math.floor(y-ymax));v<min(h,y+ymax);v++){
     let b=(v-y)/S,span=1-det*b*b
     if(span<=0)continue
     let ux=x-b*qb*S/qa,dx=S*sqrt(span/qa)+1
     for(let u=max(0,Math.floor(ux-dx));u<min(w,ux+dx);u++){
       let a=(u-x)/S,j=v*w+u,f=a*ac+b*bc
       let d=f*f-cc*(a*a*aa+2*a*b*ab+b*b*bb-1)
       if(d<=0)continue
       let q=(sqrt(d)-f)/cc,D=z+q
       if(D<depth[j]||cy-(v-h/2)/S*cp+(D-cy*sp-90*cp)*sp<0)continue
       depth[j]=D
       let nx=aa*a+ab*b+ac*q,ny=ab*a+bb*b+bc*q,nz=f+cc*q
       let l=1/sqrt(nx*nx+ny*ny+nz*nz);nx*=l;ny*=l;nz*=l
       let light=.65+.51*max(0,-.52*nx-.68*ny+.52*nz)-.125*ny
       let rim=(1-nz)**3,half=-.29*nx-.35*ny+.89*nz,spec=half>.7?gloss*210*half**24:0
       let i=j*4
       buf[i]=(col>>16)*light+rim*60+spec;buf[i+1]=(col>>8&255)*light+rim*39+spec;buf[i+2]=(col&255)*light+rim*27+spec+5
     }
   }
 }
 const ball=(p,r,c,g)=>solid(p,r,r,r,c,axes,g)
 function limb(a,b,r,c,g=.08){
   let d=sub(b,a),u=unit(d),v=unit(cross(u,abs(u[2])>.95?X:Z))
   solid(lerp(a,b,.5),r,hypot(...d)*.5+r*.8,r,c,[v,u,cross(u,v)],g)
 }
 return function scene(t){
   const ease=(s,e)=>smooth((t-s)/(e-s)),pulse=(a,b,c,d)=>ease(a,b)-ease(c,d)
   const close=t>=17.1&&t<24.55
   cx=close?79:t<3.24?-25:t<6.85?25:t>=10&&t<13.4?-36:t>=13.4&&t<17.1?38:0
   cy=close?61:t>=10&&t<17.1?165:181
   S=w/360*(close?1.88+.18*ease(20.7,24.4):t>=10&&t<17.1?1.11:1+.04*sin(t*1.4))
   sp=close?.073:.16+.04*cos(t*.85);cp=sqrt(1-sp*sp)
   depth.fill(-1e6)
   const table=screen([0,0,-65])[1]
   for(let y=0;y<h;y++){
     let v=y/h,dy=(y-table)/S,plank=Math.floor(dy/27),line=4*cos(dy*5)+8*sin(plank*3.8)-min(105,dy*.33),dz=(dy-155*sp)/13
     for(let x=0;x<w;x++){
       let a=(x-w/2)/S+cx,j=(y*w+x)*4
       let r=78+v*393,g=179+v*150,b=212+v*41
       if(dy<0&&dy>-39){r=129;g=158;b=65}
       if(dy>=0){
         let V=8*sin(a*.02+dy*1.7+sin(a*.036+plank*9))+line
         if(dy%27<1.1)V-=42
         if(abs(dz)<1){let dx=(abs(a)-79)/62;V-=91*max(0,1-dx*dx-dz*dz)}
         r=218+V;g=136+V*.83;b=72+V*.43
       }
       buf[j]=r;buf[j+1]=g;buf[j+2]=b;buf[j+3]=255
     }
   }
   for(let i=-2;i<=2;i++){
     solid([i*130,64+20*sin(i*7),-360],148,137,36,0x71adb0)
     solid([i*164,51+24*cos(i),-240],143,101,33,0x629377)
     for(let j=0;j<3;j++)solid([i*216+j*25+43,301+12*cos(j*4)+i*45,-290],31,16+j*2,10,0xfff9df)
   }
   for(let s of [-1,1]){
     let x=s*168
     limb([x,0,-150],[x+s*21,198,-150],12,0x80513a)
     for(let j=0;j<17;j++)ball([x+51*cos(j*2.4),202+38*sin(j*3.8)+s*24,-141+j],28+j%4*6,[0x669333,0x86b642,0xaac948,0x4e963e][j%4])
     for(let j=0;j<10;j++)ball([x+34*cos(j*5),55+20*sin(j*2),-97],26,0x558634)
   }
   for(let i=0;i<18;i++)limb([91+i*6,106,-102],[91+i*6,148,-136],5,i%2?0xd65629:0xe7743f)
   // Head, gaze, eyebrows and changing expression.
   const shift=-1+2*ease(2.78,3.4)-2*ease(9.25,10.12)+2*ease(12.85,13.6)-ease(26.9,28.2)
   const surprise=pulse(1.25,1.66,2.4,3)+pulse(4.18,4.68,5.35,6)
   const happy=clamp(pulse(4.48,5.3,7.9,8.65)+ease(23.85,25.5)+.12)
   const tilt=shift*.24,lean=sin(t*2.35)*2+7*surprise+11*pulse(13.55,14.7,16.4,17)
   const x=shift*17,skin=0xc97544,light=0xe99055,hair=0x271921,shirt=0x007e85,gold=0xffb637
   solid([x*.4,89,-43],86,111,51,shirt)
   solid([x*.6,143,-41],99,56,51,shirt)
   limb([x*.7,172,-38],[x,232,-31],29,skin)
   for(let s of [-1,1]){
     limb([x*.65+s*33,193,-9],[x*.65+s*10,155,12],13,0x00a4a5)
     limb([x*.65+s*28,182,2],[x*.65+s*10,156,14],3,0xffd373)
   }
   for(let y=0;y<4;y++)ball([x*.53,138-21*y,10],3,gold)
   let nod=.13+.095*sin(3*t)+surprise*.12-.1*ease(27.5,28)
   let right=[cos(tilt),0,-sin(tilt)],front=[sin(tilt)*cos(nod),-sin(nod),cos(tilt)*cos(nod)],up=cross(front,right)
   let head=[x,267-lean,-30+lean],basis=[right,up,front]
   function at(a,b,c){return add(head,add(mul(right,a),add(mul(up,b),mul(front,c))))}
   function face(a,b,c,u,v,d,col){solid(at(a,b,c),u,v,d,col,basis)}
   face(0,0,0,69,81,62,skin);face(0,-29,15,59,51,49,skin)
   for(let i=-4;i<=4;i++){
     let a=i*.355
     face(61*sin(a),39+29*cos(a)+5*sin(i*1.4),14+14*cos(a),21,21+3*cos(i*2),23,hair)
   }
   face(0,40,-13,72,53,61,hair);face(-14,55,44,39,15,19,0x352229)
   let blink=1
   for(let tt of [2.78,6.69,9.6,12.96,16.55,25.2,29.65])blink-=.95*exp(-((t-tt)**2)/.004)
   for(let s of [-1,1]){
     face(s*66,-10,-2,13,19,12,light);face(s*69,-10,7,7,11,4,0x9b442d)
     face(s*25,5,54,17,blink*(15+3*surprise),10*blink,0xfff6dd)
     if(blink>.33){
       let k=s*25+shift*4,ey=4-4*abs(shift)+surprise*1.9
       face(k,ey,62,8.4,blink*10,5,0x512b18);face(k,ey,66,5.5,blink*7,2.6,0x20141c)
       face(k-2.5,ey+3,68,2,2,1.4,0xffffff)
     }
     let br=26+8*surprise+(s===1?6:0)*pulse(6.8,7.2,8.9,9.65)
     limb(at(s*11,br,57),at(s*29,br+3,53),4.3,hair)
     limb(at(s*29,br+3,53),at(s*42,br-2,45),3.9,hair)
     limb(at(s*3,-25,65),at(s*24,-29,59),6.5,hair)
   }
   face(0,-11,64,11,12,12,light);face(0,35,56,3.8,6,2,0xb7291c)
   face(0,-41,63,9+11*happy,3+5*surprise+4*happy,3,0x551c20)
   if(happy>.34)face(0,-39,65,15*happy,3.2*happy,2,0xfff9de)
   for(let s of [-1,1])limb(at(s*7,-40,64),at(s*(10+11*happy),-40+6*happy,60),1.85,0x622428)
   const drop=t<3.24?1.04:t<6.85?4.09:21.12,dt=t-drop
   const showEgg=t<6.85||t>=20.75,side=t<3.24?-1:1
   const start=202-20*ease(drop-.98,drop-.16),bottom=side>0?86:37,sink=clamp(dt/.72)
   let height=dt<0?start:bottom+(182-bottom)*(1-sink*sink)**2
   if(side>0&&dt>.43)height-=13*sin((dt-.43)*8)*exp(-max(0,dt-.65)*4)
   const pour=pulse(9.95,10.73,12.62,13.26),salt=pulse(13.32,14.15,16.42,17.09)
   const explain=pulse(6.8,7.6,9.46,10.05)+pulse(24.48,25.2,26.84,27.66)
   const invite=pulse(27.4,28.15,30.96,31.8)
   for(let s of [-1,1]){
     let grip=showEgg&&side===s?1-ease(drop+.14,drop+.9):0
     let open=showEgg&&side===s?ease(drop-.12,drop+.19):1
     let arm=[s*125,-38+sin(t*2+s)*2,-15]
     arm=lerp(arm,[s*80,max(182,start)+19+24*open,66-12*open],grip)
     arm=lerp(arm,[s*(132+4*sin(t*5)),184+6*sin(t*6),79],s<0?pour:salt)
     let point=s>0?explain:0
     arm=lerp(arm,[s*118,171+6*sin(5*t),76],point)
     arm=lerp(arm,[s*(113+10*sin(t*4)),159+13*sin(t*3+s),62],invite)
     let shoulder=[x*.5+s*79,146,-38]
     let mid=lerp(shoulder,arm,.5),dir=unit(sub(arm,shoulder)),pole=[s*.87,-1,-.25]
     let out=unit(sub(pole,mul(dir,dot(pole,dir))))
     let elbow=add(mid,mul(out,sqrt(max(0,98**2-dot(sub(arm,shoulder),sub(arm,shoulder))*.25))))
     limb(shoulder,elbow,22,skin);limb(shoulder,lerp(shoulder,elbow,.66),28,shirt)
     limb(elbow,arm,19,skin);ball(elbow,19,skin)
     ball(lerp(elbow,arm,.76),18,s>0?gold:0xc93026,.28)
     solid(arm,24,18,14,skin)
     for(let k=0;k<4;k++){
       let offset=(k-1.5)*9
       let a=add(arm,[offset,-3,6]),b=add(a,[0,-13,9]),c=add(b,[0,-9,4])
       b=lerp(b,add(arm,[s*(24+11*open),-14+offset,24+offset*.38]),grip)
       c=lerp(c,add(arm,[s*(19+23*open-4*cos((k-1.5)*.38)),-27+offset,47+offset*.58]),grip)
       if(k===0){b=lerp(b,add(a,[-s*10,-17,8]),point);c=lerp(c,add(a,[-s*22,-30,16]),point)}
       b=lerp(b,add(a,[offset*.32,9,14]),invite)
       c=lerp(c,add(a,[offset*.61,21+6*cos(k-1.5),25]),invite)
       limb(a,b,5.1,light);limb(b,c,4.9,light);ball(b,5,light)
     }
     let base=add(arm,[-17*s,1,6]),kn=add(base,[-s*(9+open*6),-6,15])
     limb(base,kn,7,light);limb(kn,add(kn,[s*(8-10*open),-14,18]),6.7,light)
   }
   if(pour>.95){
     let src=[-133,185+(1-pour)*52,107],lip=[-80,168+(1-pour)*96,100]
     limb(src,lip,21,0x3caad3,.35);ball(src,28,0x2383ab)
     limb(add(lip,[-4,11,0]),add(lip,[3,-7,0]),6,0xb7f8ff)
     if(t>10.7&&t<12.58){
       limb(lip,[-79,9+ease(10.7,12.57)*94,91],6.6,0x83e3fc,.55)
       for(let j=0;j<8;j++)ball([-78+sin(j*4)*5,165-((t*1.7+j/8)%1)*132,98],2.4,0xd7faff)
     }
   }
   if(salt>.83){
     let end=[79+7*sin(9*t),167-106*ease(14.8,15.28)+86*ease(16.18,16.68),95+sin(t*10)*13]
     limb([137,184+6*sin(t*6),93],end,3.5,0xb8c7ca,.6)
     solid(end,19,5,10,0xd3d9d6,axes,.55)
     if(t<14.5)solid(add(end,[0,6,0]),15,9*(1-ease(14,14.5)),8,0xfff8e4)
   }
   if(showEgg){
     let pos=[side*79,height,95]
     solid(pos,24.5,33,24.5,0xffb456,axes,.32)
     solid(add(pos,[0,-6,0]),25.5,27,25.5,0xffb456,axes,.29)
     for(let j=0;j<16;j++){
       let a=sin(j*84)*17,b=cos(j*7)*19,f=1-(a/25)**2-(b/33)**2
       if(f>0)ball(add(pos,[a,b,24.8*sqrt(f)]),j%3*.45+.64,0xbf6e33)
     }
   }
   for(let s of [-1,1]){
     let level=s<0&&t>=10&&t<13.4?5+95*ease(10.7,12.57):100
     let [u,v]=screen([s*79,0,95]),radius=51,top=131*cp
     for(let i=max(0,Math.floor(u-radius*S));i<min(w,u+radius*S);i++){
       let a=(i-u)/S,n=a/radius,edge=sqrt(max(0,1-n*n)),r=edge*radius*sp
       let wave=showEgg&&side===s&&dt>.35?4*sin(17*dt+abs(n)*5)*exp(-max(0,dt-.44)*3):0
       for(let j=max(0,Math.floor(v-(top+r+3)*S));j<min(h,v+(r+3)*S);j++){
         let b=(v-j)/S,k=j*w+i
         if(depth[k]>(95+edge*radius)*cp+b*sp+2)continue
         if(abs(abs(b-top)-r)<1.7){paint(k,0xeafffb,.92);continue}
         if(b>top+r||b< -r)continue
         let surface=level*cp+wave
         if(b<surface+r&&b>4-r){
           if(b<surface-r)paint(k,0x00bbdc,depth[k]>47?.14:.67+.13*(1-b/100))
           else if(depth[k]<75||b<surface)paint(k,0x9cfcff,.64)
           if(abs(b-surface+r)<1.25)paint(k,0xdaffff,.85)
         }else paint(k,0xb3effc,.15)
         if(b<6-r||abs(n)>.958)paint(k,0xf2ffff,.75)
         else if(abs(n+.76)<.05&&b<114&&b>25||abs(n-.86)<.024&&b>10&&b<87)paint(k,0xf2ffff,.69)
         else paint(k,0xdfedff,.29*n**6)
       }
     }
   }
   if(t>14&&t<20.8)for(let j=0;j<83;j++){
     let v=clamp((t-14-j*.011)*1.34),phase=t*2.8+j*4.6
     if(t<14+j*.011)continue
     let a=79+sin(phase)*v*(12+j%27),y=165*(1-v)+(14+(j*37)%76)*v+sin(phase)*4
     let rad=2.28*(1-ease(16+j*.035,18+j*.031))
     if(rad>.13)ball([a,y,103+cos(j*3)*23],rad,0xfaffff)
   }
   if(showEgg&&dt>.39&&dt<1.22)for(let j=0;j<12;j++){
     let q=(dt-.39)/.83
     ball([side*79+sin(j*2.4)*(27+q*20),100+(26+j*4)*4*q*(1-q),100+cos(j*2.4)*30],3.3*(1-q),0xacfaff)
   }
   if(t>21.68&&t<24.53)for(let s of [-1,0,1]){
     let a=79+26*s,l=10+30*ease(21.68,22.7)+2*sin(t*7),p=[a,l,122]
     limb([a,13,122],p,2.6,0xffce41)
     for(let d of [-1,1])limb([a+6*d,l-7,122],p,2.6,0xffce41)
   }
   return {height,side,showEgg,shift,blink}
 }
}
const scriptLines=["ఈ గుడ్డు నీళ్లలో ఎందుకు మునిగిపోయింది?","మరి ఇదే గుడ్డు ఇక్కడ ఎలా తేలింది?","రహస్యం గుడ్డులో లేదు... నీళ్లలో ఉంది.","మొదటి గ్లాసులో మామూలు నీళ్లు పోశాం.","రెండో గ్లాసులో బాగా ఉప్పు కలిపాం.","ఉప్పు కరిగితే నీళ్ల సాంద్రత పెరుగుతుంది.","ఇప్పుడు నీళ్లు గుడ్డుని మరింత బలంగా పైకి నెడతాయి.","అందుకే మునిగిన గుడ్డే ఇప్పుడు తేలుతోంది.","మీరు ఇంట్లో ఈ ప్రయోగం చేసి చూశారా?"]
const phrases=[[0,"ఈ గుడ్డు *నీళ్లలో"],[1.4,"ఎందుకు *మునిగిపోయింది?"],[3.24,"మరి *ఇదే గుడ్డు"],[4.65,"ఇక్కడ ఎలా *తేలింది?"],[6.85,"రహస్యం గుడ్డులో *లేదు..."],[8.65,"*నీళ్లలో ఉంది."],[10,"మొదటి *గ్లాసులో"],[11.35,"*మామూలు నీళ్లు పోశాం."],[13.4,"రెండో *గ్లాసులో"],[14.6,"బాగా *ఉప్పు కలిపాం."],[17.1,"*ఉప్పు కరిగితే"],[18.45,"నీళ్ల *సాంద్రత పెరుగుతుంది."],[20.75,"ఇప్పుడు నీళ్లు *గుడ్డుని"],[22.12,"మరింత *బలంగా"],[23.12,"*పైకి నెడతాయి."],[24.55,"అందుకే మునిగిన *గుడ్డే"],[26.05,"ఇప్పుడు *తేలుతోంది."],[27.8,"మీరు ఇంట్లో ఈ *ప్రయోగం"],[29.55,"చేసి *చూశారా?"]]
function captionAt(t){return phrases.filter(c=>c[0]<=t).at(-1)[1]}
function painter(canvas,film,face='Noto Sans Telugu'){
 const ctx=canvas.getContext('2d'),g=film.getContext('2d'),w=film.width,h=film.height
 const pixels=g.createImageData(w,h),scene=buildScene(w,h,pixels.data)
 function text(phrase,y,size,top=false){
   let words=phrase.split(' '),clean=phrase.replaceAll('*','')
   const font=px=>'800 '+px+'px "'+face+'", "Nirmala UI", "Gautami", sans-serif'
   ctx.font=font(size)
   const measure=()=>ctx.measureText(clean).width
   size*=Math.min(1,302/Math.max(1,measure()))
   ctx.font=font(size)
   let width=measure(),x=180-width/2
   ctx.fillStyle=top?'rgba(22,37,46,.91)':'rgba(25,20,19,.92)'
   ctx.beginPath()
   if(ctx.roundRect)ctx.roundRect(x-11,y-size*1.18,width+22,size*1.83,10)
   else ctx.rect(x-11,y-size*1.18,width+22,size*1.83)
   ctx.fill()
   ctx.lineJoin='round';ctx.lineWidth=3.1;ctx.strokeStyle='#160f11'
   for(const word of words){
      let str=word.replace('*','')
      ctx.fillStyle=word[0]==='*'?(top?'#ffda60':'#ff9e36'):'#fffefa'
      ctx.strokeText(str,x,y);ctx.fillText(str,x,y)
      x+=ctx.measureText(str+' ').width
   }
 }
 return function draw(seconds){
   let t=Math.max(0,Math.min(31.6,seconds)),pose=scene(t)
   g.putImageData(pixels,0,0)
   ctx.save();ctx.scale(canvas.width/360,canvas.height/640)
   ctx.drawImage(film,0,0,360,640)
   if(t<6.85)text(t<3.24?'ఎందుకు *మునిగింది?':'ఇదే గుడ్డు *తేలిందా?',70,23,true)
   if(t>=17.1&&t<24.55)text(t<20.75?'*ఉప్పు నీళ్లు':'*పైకి నెట్టే బలం',70,22,true)
   text(captionAt(t),551,23)
   ctx.restore()
   return pose
 }
}
if(typeof module!=='undefined'&&module.exports)module.exports={buildScene,painter,captionAt,phrases,scriptLines}
if (require.main===module) {
 const fs=require('node:fs'), {createCanvas,GlobalFonts}=require('@napi-rs/canvas')
 if(!GlobalFonts.has('Noto Sans Telugu'))throw Error('Missing Telugu font')
 const ep=JSON.parse(fs.readFileSync(process.argv[2],'utf8'))
 const canvas=createCanvas(1080,1920)
 const draw=painter(canvas,createCanvas(540,960))
 for(const row of ep.rows){
   const marks=[0,...row.caps.map(c=>c.end)]
   const times=phrases.map(p=>p[0]).filter(x=>x>=row.start&&x<row.end).concat(row.end)
   if(times.length!==marks.length)throw Error('Caption timeline mismatch')
   for(let j=0;j<row.frames;j++){
     const u=j/row.frames,k=row.caps.findIndex(c=>u<c.end)
     const t=times[k]+(times[k+1]-times[k])*(u-marks[k])/(marks[k+1]-marks[k])
     draw(t)
     const b=canvas.toBuffer('image/jpeg',94)
     for(let i=0;i<b.length;)i+=fs.writeSync(1,b,i,b.length-i)
   }
 }
}
