// Same vector scene for the browser proof and the full-resolution encoder.
function makeStage(canvas, story, font) {
  const c = canvas.getContext('2d'), S=canvas.width/540, ink='#321c28', gold='#ffce51'
  const {sin,cos,PI}=Math, tau=PI*2
  const save=()=>c.save(), back=()=>c.restore(), at=(x,y)=>c.translate(x,y)
  function paint(fill,line,w=2) {
    if(fill){c.fillStyle=fill;c.fill()}
    if(line){c.strokeStyle=line;c.lineWidth=w;c.stroke()}
  }
  function box(x,y,w,h,f,l=null,r=0) {
    c.beginPath();c.roundRect(x,y,w,h,r);paint(f,l)
  }
  function oval(x,y,w,h,f,l=null,a=0) {
    c.beginPath();c.ellipse(x,y,w,h,a,0,tau);paint(f,l)
  }
  function path(p,f,l,w) {
    c.beginPath();c.moveTo(p[0],p[1])
    for(let i=2;i<p.length;i+=2)c.lineTo(p[i],p[i+1])
    if(f)c.closePath()
    paint(f,l,w)
  }
  function q(x,y,a,b,X,Y,l,w){
    c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(a,b,X,Y);paint(null,l,w)
  }
  function grad(y,h,a,b) {
    const g=c.createLinearGradient(0,y,0,y+h);g.addColorStop(0,a);g.addColorStop(1,b);return g
  }
  function label(str,x,y,size,color,max=440) {
    do{c.font='bold '+size--+'px "'+font+'"'}while(c.measureText(str).width>max&&size>12)
    c.textAlign='center';c.textBaseline='middle';c.fillStyle=color;c.fillText(str,x,y,max)
  }
  function palm(x,y,k,t,night) {
    save();at(x,y);c.scale(k,k)
    q(0,0,46,-140,5,-270,'#603e31',21)
    q(-5,0,39,-140,0,-270,'#a36542',7)
    at(5,-270);c.rotate(.045*sin(t*2+x))
    for(let j=-3;j<=3;j++){
      save();c.rotate(j*.67)
      for(let i=0;i<8;i++){
        const y=-i*15
        path([0,y,32-i*2,y+20,3,y-24,0,y-16,-4,y-24,-30+i*2,y+19],
             night?'#0b4149':(j%2?'#27825b':'#3c9851'))
      }
      q(0,0,6,-61,0,-127,night?'#256065':'#85b537',3);back()
    }
    oval(-8,0,12,16,'#87501e');oval(10,5,11,16,'#bb742f');back()
  }
  function farmworld(scene,t){
    const rain=scene==='farmrain', dry=scene==='farmdry', work=scene==='farmwork', green=scene==='farmgreen'
    box(0,0,540,960,grad(0,960,rain?'#435a6e':'#7bc8e5',rain?'#a4b3a7':'#ffdda7'))
    if(!rain)oval(435,164,42,42,'#fff5a3')
    for(let j=0;j<5;j++){
      const x=j*145-20,y=150+(j%2)*38
      oval(x,y,60,17,rain?'#637383':'#f7f5da');oval(x-22,y-10,24,18,rain?'#637383':'#f7f5da')
    }
    path([0,365,90,270,188,335,279,254,369,330,461,270,540,350,540,535,0,535],green?'#719b66':'#b9a571')
    box(0,405,540,555,grad(405,555,green?'#a8cf69':rain?'#927656':'#e8c38f',green?'#547b38':'#bf8860'))
    for(let j=0;j<8;j++){
      const x=-95+j*105
      path([273+(x-273)*.36,410,x,960],null,green?'#447c34':'#b38a61',6)
      if(green)for(let k=0;k<8;k++){
        const y=470+k*53,x1=273+(x-273)*(y-390)/570
        path([x1,y+16,x1,y-12],null,'#326b2b',3)
        q(x1,y,x1-19,y-21,x1-23,y-23,'#6fa63a',5)
        q(x1,y,x1+18,y-20,x1+21,y-27,'#6fa63a',5)
      }
    }
    path([287,408,316,408,472,697,540,773,540,960,433,960,337,716],green||rain?'#39a9cb':'#9f755a','#7b6548',3)
    if(green||rain)for(let k=0;k<9;k++){
      const y=460+k*48,x=300+(y-410)*.3
      q(x,y,x+12,y+5*sin(t*4+k),x+28,y,'#b9e9ee',2)
    }
    if(dry)for(let j=0;j<7;j++)for(let k=0;k<5;k++){
      const x=j*89-16,y=542+k*83+(j%2)*13
      path([x,y,x+13,y+8,x+20,y-4,x+39,y+16],null,'#986348',2)
    }
    if(work){
      for(let k=0;k<5;k++)oval(315+k*20,620-k*12,14,8,'#7a5545')
      path([330,560,388,650],null,'#674832',7)
      path([381,642,408,648,407,666,385,669],'#a9b1ad','#4e5051',2)
    }
    palm(46,410,.54,t,false);palm(494,419,.52,t,false)
    if(rain)for(let k=0;k<80;k++){
      const x=(k*47+t*28)%560,y=(k*67+t*420)%750
      path([x,y,x-4,y+19],null,'#d2ecf0b0',2)
    }
  }
  function world(scene,t){
    if(scene.startsWith('farm'))return farmworld(scene,t)
    const night=scene==='night', forest=scene==='forest', palace=scene==='palace'
    box(-60,-60,660,1100,grad(0,520,night?'#0d1645':'#51bbe4',night?'#546ba0':'#ffebba'))
    if(night)for(let i=1;i<65;i++)oval((i*173)%550,50+(i*i*53)%245,1.1,1.1,'#ffffffb0')
    const sx=night?390:128
    for(let i=4;i>=1;i--)oval(sx,179,26+i*13,26+i*13,'#ffeba512')
    oval(sx,179,39,39,'#ffefbc')
    if(night)oval(sx+15,165,34,34,'#233468')
    for(let i=0;i<3;i++){
      const x=(t*3+i*270)%800-130,y=200+sin(i*4)*44
      for(let j=0;j<4;j++)oval(x+26*j,y,36,10+14*sin(j),night?'#415889':'#fffae3')
    }
    for(let i=0;i<9;i++)oval(72*i,464,126,120+65*sin(i*4),night?'#1e405c':'#64ad93')
    for(let i=0;i<18;i++)oval(i*35,485,58,47+29*cos(i*2),night?'#123543':'#367959')
    box(-60,500,660,570,grad(500,470,night?'#706276':'#e6a364',night?'#202d50':'#ffda94'))
    for(let i=0;i<120;i++)oval(i*113%552,510+i*i*13%450,2+i%7,1+i%3,'#4a23231a')
    palm(8,518,.93,t,night);palm(542,502,.77,t,night)
    if(!forest){
      box(65,333,410,195,grad(333,195,night?'#4a3653':'#ae5739',night?'#886050':'#ffcc80'),ink)
      box(54,508,432,25,'#964636',ink)
      for(let x of [96,366]){
        box(x,379,79,97,'#482c32','#ed9962',5)
        box(x+7,386,65,83,grad(386,80,night?'#ffad35':'#174655',night?'#ffe296':'#317976'))
        for(let j=1;j<4;j++)box(x+j*18,382,5,90,'#593533')
        box(x-4,467,88,9,'#f8b05b',ink)
      }
      box(208,369,123,153,'#783629',ink)
      for(let j=0;j<8;j++)box(216+j*13,377,12,136,j%2?'#18565a':'#1f6663')
      box(265,377,6,136,ink);oval(278,451,5,5,gold,ink)
      box(182,515,175,14,'#c57950',ink);box(165,529,209,12,'#f6bd78',ink)
      if(palace){
        for(let j=0;j<3;j++){
          const x=120+150*j,y=j===1?195:230
          box(x-54,y+28,108,92,'#ffc65f',ink)
          oval(x,y+28,54,38,'#cc4340',ink)
          path([x-8,y-9,x,y-39,x+8,y-9],gold,ink)
        }
      }
      path([38,339,96,271,444,271,502,339],night?'#762f3b':'#bc3829',ink,4)
      for(let i=0;i<36;i++)q(96+i*10,274,71+i*11.3,312,43+i*12.85,337,night?'#9a4541':'#e9582f',6)
      box(35,336,470,11,'#582734',ink,4)
      for(let i=0;i<=44;i++)oval(49+i*10,350+19*Math.abs(sin(i*PI/11)),5,7,i%2?'#ef6023':gold)
      const sign=scene==='school'||night?'మన బడి':palace?'రాజసభ':scene==='market'?'వారపు సంత':'మన ఊరు'
      box(184,291,172,53,'#153e45','#ffdb79',6);label(sign,270,320,26,'#fff0b5',156)
      if(scene==='market'){
        box(20,480,170,55,'#914236',ink)
        for(let i=0;i<15;i++)oval(30+i%8*20,470-19*Math.floor(i/8),12,12,i%3?'#ffa12c':'#97c644',ink)
        for(let x of [45,160])oval(x,535,27,27,'#593138',ink)
      }
    }else{
      palm(151,532,.75,t,false);palm(438,535,.93,t,false)
      path([245,462,300,462,470,537,172,537],'#67bcc2')
    }
    for(let i=0;i<15;i++){
      const x=(i%2?520:20)+24*sin(i*3),y=533+21*sin(i)
      oval(x,y,11,41,night?'#124047':i%3?'#3f9050':'#96bd38',null,sin(i*8))
    }
    if(night)for(let j=0;j<16;j++){
      let x=270+243*sin(j*45+.14*t),y=470+131*cos(j*3+.52*t)
      oval(x,y,6,6,'#ffee7325');oval(x,y,2,2,'#fff899')
    }
  }
  function person(f,x,y,k,dir,t,active,level,mood,epic) {
    save();at(x,y);c.scale(dir*k,k)
    const old=!f&&!epic, skin=f?'#c77547':'#ac5935', hair=old?'#e2d3b3':'#281927'
    const dress=f?'#0f9288':epic?'#df6a24':'#f3e1b4', trim=f?'#cb3545':epic?'#156a71':'#a33833'
    const breath=sin(t*3+(f?1:3)), gesture=active?sin(t*5)*.25+.66:.07
    oval(0,0,89,13,'#3b15334d')
    for(let j of [-1,1]){
      box(20*j-10,-48,20,46,skin,ink,8)
      oval(j*23,-5,22,9,skin,ink);oval(j*23,-2,23,7,'#632f28',ink)
    }
    at(0,breath*1.6)
    if(f)for(let i=0;i<6;i++)oval(-55-i,-185+i*17,17-i,18,hair,ink)
    function arm(side){
      const a=side===1?gesture:-.2
      let ex=side*69,ey=-114-17*a,hx=side*(63+39*a),hy=-77-95*a
      for(let [color,w] of [[ink,23],[skin,18]])path([side*42,-153,ex,ey,hx,hy],null,color,w)
      q(side*39,-155,side*52,-152,side*60,-135,dress,27)
      oval(hx,hy,13,14,skin,ink);oval(hx-7,hy-8,6,8,skin)
      if(f)q(hx-10,hy-13,hx,hy-8,hx+8,hy-14,gold,4)
    }
    arm(-1)
    path([-36,-125,37,-125,55,-32,3,-24,-55,-32],f?'#087774':'#fff0c7',ink,3)
    for(let j=-2;j<=2;j++)q(j*13,-104,j*15,-53,j*20,-35,f?'#13615c':'#e9c695',2)
    q(-53,-40,0,-27,52,-40,f?gold:trim,5)
    box(-47,-171,94,91,dress,ink,24)
    path([-36,-166,44,-96,51,-66,26,-73,-50,-139],trim,ink)
    q(-42,-144,2,-109,45,-81,gold,4);arm(1)
    at(0,-227+breath*2);c.rotate((active?.036*sin(t*5):.018*breath)+(mood==='worry'?-.08:0))
    if(f)oval(-59,-42,41,44,hair,ink)
    for(let j of [-1,1]){
      oval(j*72,9,14,20,skin,ink)
      if(f||epic)oval(j*76,27,7,10,gold,ink)
    }
    oval(0,0,76,73,grad(-57,125,f?'#ffbf7d':'#eda363',skin),ink)
    if(old){
      oval(-5,-62,82,36,'#ffe7b1',ink,-.06)
      oval(0,-72,81,25,'#fff1c8',ink,.14)
      oval(-4,-72,80,19,'#ffcd72',ink,-.18)
      q(-62,-59,-1,-64,52,-88,'#fff1b7',6)
      box(-81,-61,17,79,'#ffe6a8',ink,6)
    }else{
      oval(-5,-55,74,35,hair,ink)
      oval(-36,-43,53,26,hair,null,-.48);oval(45,-47,44,26,hair,null,.7)
      q(-67,-61,-43,-79,-14,-74,'#503045',5)
      oval(11,-21,4,5,'#bb1831')
      if(epic){
        path([-66,-45,-73,-97,-32,-78,0,-130,35,-79,72,-99,63,-46],gold,ink,3)
        box(-68,-61,136,16,'#f7a529',ink,6);oval(5,-74,13,16,trim,ink)
      }
    }
    for(let j of [-1,1]){
      const X=10+j*30,Y=6, blink=(t+(f?1.05:2.4))%3.7<.12
      if(!blink){
        oval(X,Y,21,mood==='shock'?26:22,'#fff8e9',ink)
        oval(X+5,Y+1,14,17,'#67322a',ink);oval(X+6,Y+1,10,14,ink)
        oval(X+3,Y-6,5,5,'white');oval(X+10,Y+7,2,2,'white')
        if(old)oval(X,Y,24,25,null,ink)
      }else q(X-17,Y,X,Y+5,X+17,Y,ink,4)
      const tilt=mood==='worry'?j*8:mood==='shock'?-4:0
      q(X-16,-19-tilt,X,-31-(mood==='shock'?6:0),X+15,-19+tilt,ink,4)
      oval(j*49,31,11,5,'#d5483d55')
    }
    if(old)q(4,5,10,0,16,5,ink,3)
    q(10,16,23,22,10,24,'#973d2b',2)
    const open=active?Math.min(14,level*15):0
    if(open>1){
      oval(12,46,10+open*.39,open,'#4a1426',ink)
      if(open>5)oval(12,46+open*.52,8,open*.32,'#ff8677')
    }else if(mood==='shock')oval(12,46,5,7,ink)
    else q(-3,45,12,mood==='worry'?35:58,27,45,ink,3)
    if(old)for(let j of [-1,1])oval(11+j*15,33,19,6,'#f6e6cd',ink,j*.19)
    back()
  }
  function prop(id,t){
    save();at(263,420+6*sin(t*3));c.rotate(.065*sin(t*2))
    for(let j=0;j<14;j++){
      save();c.rotate(t*.1+j*tau/14);path([0,-119,8,-164,-8,-164],'#ffe5a390');back()
    }
    oval(0,0,134,134,'#271829bd','#ffe6a6')
    if(id==='bell'){
      c.rotate(.28*sin(t*7));oval(0,-85,19,25,null,gold)
      oval(-17*sin(t*9),70,21,24,'#fc9420',ink)
      c.beginPath();c.moveTo(-89,64);c.bezierCurveTo(-39,8,-86,-79,0,-79)
      c.bezierCurveTo(86,-79,39,8,89,64);c.closePath();paint(grad(-90,145,'#fff786','#e57b1c'),ink,4)
      box(-94,51,188,23,gold,ink,11);q(-38,-48,-52,-26,-52,5,'#fff9ae',10)
    }else if(id==='key'){
      c.rotate(.65);box(-10,-34,20,126,gold,ink,5);box(2,52,40,21,gold,ink);box(0,80,30,14,gold,ink)
      oval(0,-59,41,41,gold,ink);oval(0,-59,22,22,'#352336',ink)
    }else if(id==='lamp'){
      oval(0,-26,70,78,'#ffc74650');oval(0,-29,25,54,'#ff981f');oval(0,-20,13,36,'#fff997')
      box(-72,22,144,21,gold,ink,9);path([-65,43,65,43,24,79,-24,79],'#de7022',ink)
    }else if(id==='letter'){
      box(-99,-64,198,130,'#f5cd88',ink,7);path([-99,-62,0,18,99,-62],'#fff2bc',ink)
      oval(0,13,19,19,'#b82332',ink)
    }else{
      box(-93,-76,186,152,'#c57437',ink,10);box(-81,-64,162,128,'#153f44',ink,6)
      label(story.kind==='pilot'?(story.part===1?'చిట్టి':'సీతమ్మ'):'అ ఆ',0,0,41,'#fffbce',147)
      box(32,51,36,10,'white',ink,3)
    }
    back()
  }
  return function draw(row,time,u,level,caption){
    c.setTransform(S,0,0,S,0,0);c.lineCap='round';c.lineJoin='round'
    const [scene,who,shot,emotion]=row, face=shot==='face', insert=!['wide','face'].includes(shot)
    const epic=['rama','bharata'].includes(story.kind)
    save();at(270,452);c.scale(1+.045*u,1+.045*u);at(-270+3*sin(time),-452)
    world(scene,time)
    for(let f of [true,false]){
      const active=who===(f?'f':'m')
      if(face&&who!=='n'&&!active)continue
      const solo=face&&active
      person(f,solo?260:(f?139:386),solo?825:709,solo?1.85:f?1.06:1.13,f?1:-1,time,active,level,active||who==='n'?emotion:'calm',epic)
    }
    if(insert){
      const opacity=Math.min(1,time<1?1:u*10,(1-u)*9)
      c.globalAlpha=opacity;box(-30,-30,600,1020,'#120e2885');prop(shot,time);c.globalAlpha=1
    }
    back()
    box(0,0,540,156,grad(0,156,'#080c31af','#080c3100'))
    box(88,58,350,54,'#121a35e8',null,19)
    label(story.title,263,89,28,'#fff0bc',318)
    if(!caption)return
    box(0,679,540,281,grad(679,218,'#10142a00','#10142aeb'))
    box(26,723,446,99,'#13162bec',null,18)
    const lines=caption.split('\n')
    lines.forEach((line,i)=>label(line,249,777+38*(i-(lines.length-1)/2),29,i?'#ffe183':'white',419))

  }
}
if(typeof module!=='undefined')module.exports=makeStage
