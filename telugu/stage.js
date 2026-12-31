// Same vector scene for the browser proof and the full-resolution encoder.
// A story has a stable cast; separate stories get different looks. Costume
// accents can change between episodes without changing a recurring identity.
function seeded(text) {
  let h=2166136261
  for(const ch of String(text))h=Math.imul(h^ch.codePointAt(0),16777619)>>>0
  return ()=>{h=(Math.imul(h,1664525)+1013904223)>>>0;return h/4294967296}
}
function castFor(story) {
  const choose=(r,a)=>a[Math.floor(r()*a.length)]
  const key=[story.kind,story.title].join('|')
  const context=story.cast_context||{}, text=(story.rows||[]).map(r=>(r.line||r)[4]||'').join(' ')
  const farm=context.farm??(story.rows||[]).some(r=>(r.line||r)[0].startsWith('farm'))
  const epic=['rama','bharata'].includes(story.kind)
  const skin=[['#c87b53','#ffce9e'],['#a9603e','#eaae73'],['#915033','#d69160'],['#cf8b63','#ffe0ae'],['#aa6c45','#f6b879']]
  const cloth=[['#126f82','#e4bd61','#dde8e8'],['#b54345','#fdc66d','#f5e1b5'],['#5b548c','#f2ac76','#e2d5f6'],['#397f4d','#f3cc66','#e6e6b9'],['#b86b2e','#196b70','#fff0cb'],['#41719e','#e4b8ba','#d6e3f3'],['#923e66','#f0c46e','#f1d9ce']]
  function profile(gender){
    const r=seeded(key+'|'+gender), wardrobe=seeded(key+'|'+gender+'|wardrobe')
    const child=gender==='f'?(story.kind==='pilot'||(context.f_child??/చిన్నారి|బాలిక|చిట్టి|పాప/.test(text))):(context.m_child??/బాలుడు|చిన్నబ్బాయి/.test(text))
    const old=!child&&(gender==='m'?(story.kind==='pilot'||(context.m_elder??/తాత|వృద్ధుడు/.test(text))||(!farm&&!epic&&r()>.64)):(context.f_elder??/అవ్వ|అమ్మమ్మ|వృద్ధురాలు/.test(text)))
    const sk=choose(r,skin), clothes=cloth[(Math.floor(wardrobe()*cloth.length)+(story.part||1)-1)%cloth.length]
    const hair=old?choose(r,['#d6c8ad','#a9a19a','#ebe0c4']):choose(r,['#281927','#34251c','#3e2532','#171c27'])
    const face=choose(r,['round','oval','broad','long'])
    const faceSize={round:[75,74],oval:[67,78],broad:[79,67],long:[63,83]}[face]
    return {old,child,skin:sk[0],highlight:sk[1],hair,dress:clothes[0],trim:clothes[1],lower:clothes[2],
      hairStyle:gender==='f'?choose(r,['braid','bun','pigtails','wave']):choose(r,['side','crop','swept']),
      headwear:gender==='m'&&!epic?(farm?choose(r,['wrap','scarf','bare']):old?choose(r,['wrap','bare']):'bare'):'bare',
      face,faceWidth:faceSize[0]+r()*2,faceHeight:faceSize[1]+r()*2,build:child?.83+r()*.12:.86+r()*.24,height:child?.78+r()*.12:.94+r()*.15,
      outfit:gender==='f'?choose(r,child?['skirt','tunic']:['sari','skirt','tunic']):choose(r,['shawl','kurta','vest']),
      eyeSize:18+r()*4,
      glasses:old&&r()>.37,moustache:gender==='m'&&!epic&&(old||farm||r()>.64),eye:choose(r,['#472922','#633b2d','#382727']),
      id:key+'|'+gender}
  }
  return {f:profile('f'),m:profile('m')}
}
function motionFor(row,index=0) {
  const [scene,who,shot,mood,text='']=row
  const focus=who!=='n'?who:/మేఘన|మనవరాలు|బాలిక|చిన్నారి|అమ్మాయి|సీత|చిట్టి|కుండ/.test(text)?'f':'m'
  if(scene==='farmrain')return {action:'rain',focus}
  if(scene==='farmgreen')return {action:/ధాన్యం|పంట|పంచు/.test(text)?'harvest':'celebrate',focus}
  if(scene==='farmwork'){
    if(/నీళ|కుండ/.test(text))return {action:'water',focus:'f'}
    if(/దున్న|నాటారు|తవ్వ|మట్టి|కాలువ/.test(text))return {action:'sow',focus}
    if(/విత్తన|పంచ|సహాయం|పండిద్దాం/.test(text))return {action:'share',focus}
    return {action:'work',focus}
  }
  if(scene==='farmdry')return {action:/మూట|దాచుకున్న|తెచ్చాడు/.test(text)?'seed':'survey',focus}
  // Action beats are chosen from spoken Telugu, not from a fixed looping pose.
  if(/పిల్లి|పిల్లిని|పిల్లికి/.test(text))return {action:'cat',focus}
  if(/ముందు రోజు|గతంలో|మునుపు|గుర్తొచ్చి|జ్ఞాపకం|ఏళ్ల క్రితం/.test(text))return {action:'memory',focus}
  if(/చదివి|చదివాడు|చదివింది|పుస్తకం|రాసి|రాశాడు|రాసింది/.test(text))return {action:'read',focus}
  if(/చూపించి|చూపాడు|చూపింది|వేలు|అటువైపు|ఎదురుగా/.test(text))return {action:'point',focus}
  if(/ఇచ్చాడు|ఇచ్చింది|అందించి|అందించాడు|అందించింది|తీసుకుంది|అందుకున్న/.test(text))return {action:'give',focus}
  if(/పరిగెత్త|దూసుకె|పరుగున/.test(text))return {action:'run',focus}
  if(/తెరిచి|తెరిచాడు|తెరిచింది|ఎత్తి|పట్టుకుని|ఎత్తుకున్న/.test(text))return {action:'reach',focus}
  if(/కూర్చు|వంగి|మోకాళ్ల|నమస్కరి/.test(text))return {action:'kneel',focus}
  if(/చేతులు కలిపి|చప్పట్లు|ఆనందంతో|నవ్వుతూ|సంతోషంగా/.test(text))return {action:'celebrate',focus}
  if(mood==='shock')return {action:'surprise',focus}
  if(/నడిచ|పరిగెత్త|వెళ్ళ|వెళ్ల|తిరిగి|వచ్చి/.test(text))return {action:'walk',focus}
  if(mood==='worry')return {action:'think',focus}
  if(shot!=='wide'&&shot!=='face')return {action:'look',focus}
  return {action:who==='n'?(index%3===1?'listen':'observe'):'speak',focus}
}
function makeStage(canvas, story, font) {
  const c = canvas.getContext('2d'), S=canvas.width/540, ink='#321c28', gold='#ffce51'
  const {sin,cos,PI}=Math, tau=PI*2
  const cast=castFor(story), clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x))
  const ease=x=>{x=clamp(x);return x*x*(3-2*x)}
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
  function farmworld(scene,t,u,action){
    const rain=scene==='farmrain', dry=scene==='farmdry', work=scene==='farmwork', green=scene==='farmgreen'
    box(0,0,540,960,grad(0,960,rain?'#435a6e':'#7bc8e5',rain?'#a4b3a7':'#ffdda7'))
    if(!rain)oval(435,164,42,42,'#fff5a3')
    for(let j=0;j<5;j++){
      const x=((j*145+t*(rain?8:3))%730)-95,y=150+(j%2)*38
      oval(x,y,60,17,rain?'#637383':'#f7f5da');oval(x-22,y-10,24,18,rain?'#637383':'#f7f5da')
    }
    path([0,365,90,270,188,335,279,254,369,330,461,270,540,350,540,535,0,535],green?'#719b66':'#b9a571')
    box(0,405,540,555,grad(405,555,green?'#a8cf69':rain?'#927656':'#e8c38f',green?'#547b38':'#bf8860'))
    for(let j=0;j<8;j++){
      const x=-95+j*105
      path([273+(x-273)*.36,410,x,960],null,green?'#447c34':'#b38a61',6)
      if(green||rain)for(let k=0;k<8;k++){
        const y=470+k*53,x1=273+(x-273)*(y-390)/570
        const growth=green?1:.24+.58*ease(u),sway=sin(t*2.8+j*.8+k*.2)*5*growth
        path([x1,y+16,x1+sway,y-12*growth],null,'#326b2b',2+growth)
        q(x1,y,x1-19*growth+sway,y-21*growth,x1-23*growth+sway,y-23*growth,'#6fa63a',2+3*growth)
        q(x1,y,x1+18*growth+sway,y-20*growth,x1+21*growth+sway,y-27*growth,'#6fa63a',2+3*growth)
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
      for(let k=0;k<7;k++){
        oval(80+k*62,640+(k%2)*30,20,9,'#79513d')
        oval(80+k*62,637+(k%2)*30,12,4,'#a97650')
      }
      if(action==='sow'||action==='work')for(let k=0;k<14;k++){
        const p=(t*.8+k*.17)%1,x=85+(k*61)%350+(k%2?1:-1)*p*18,y=680-26*sin(p*PI)
        oval(x,y,2.8*(1-p)+.8,2.1,'#b17c46a0')
      }
    }
    palm(46,410,.54,t,false);palm(494,419,.52,t,false)
    if(rain)for(let k=0;k<80;k++){
      const x=(k*47+t*28)%560,y=(k*67+t*420)%750
      path([x,y,x-4,y+19],null,'#d2ecf0b0',2)
    }
    if(rain)for(let k=0;k<18;k++){
      const p=(t*1.65+k*.19)%1,x=20+(k*101)%520,y=585+(k*67)%330
      c.globalAlpha=.65*(1-p);oval(x,y,3+p*12,1+p*4,null,'#c7e8e5');c.globalAlpha=1
    }
  }
  // Each setting has its own silhouettes, depth and animated environmental detail.
  function location(scene,t,u){
    const indoors=['home','classroom','library','workshop','lab'].includes(scene)
    box(-100,-100,740,1160,grad(0,960,indoors?'#afa2ac':scene==='space'?'#0b1642':'#55a5d1',indoors?'#ebc997':scene==='space'?'#313151':'#fbe1aa'))
    if(indoors){
      box(-100,530,740,530,grad(530,530,'#bc906e','#66535a'))
      for(let i=-4;i<8;i++)path([270+(i-1)*28,530,i*130,1060],null,'#8b665d',2)
      box(55,155,148,230,'#513d42',ink,9);box(65,165,128,210,grad(165,210,'#82cae7','#fff5bf'));path([129,166,129,375],null,'#79574c',7);path([65,268,193,268],null,'#79574c',7)
      path([69,377,193,377,440,710,231,710],'#ffe9a32b');
      if(scene==='library'){for(let k=0;k<3;k++){box(237,150+k*115,250,108,'#523444',ink,5);for(let j=0;j<12;j++)box(246+j*19,171+k*115+((j*7)%19),13,78-((j*7)%19),['#efad58','#76a28f','#ac5269','#597ba0'][j%4],ink,2)}}
      if(scene==='classroom'){box(220,176,260,175,'#15564e','#e2bc79',8);for(let j=0;j<4;j++)path([241,216+j*26,410-j*20,216+j*26],null,'#ffffff8c',3);box(228,460,238,30,'#895f43',ink,5);for(let x of [250,445])box(x,488,12,83,'#523b38')}
      if(scene==='workshop'||scene==='lab'){box(226,405,270,32,'#77594d',ink,5);for(let x of [250,475])box(x,437,12,118,'#493b49');for(let j=0;j<6;j++){const x=250+j*41;box(x,355,17,49,['#74bbc2','#efa45f','#9dc395'][j%3],ink,3);oval(x+8,352,10,6,'#edf1d5',ink)}for(let j=0;j<4;j++)oval(260+j*52,250,22,22,'#e3bd81','#774d45')}
      if(scene==='home'){box(238,240,223,205,'#a05d55',ink,10);box(256,258,187,165,'#f2d6a5',ink,6);box(260,468,220,20,'#795644',ink,4);oval(368,462,39,12,'#d7a068',ink);for(let j=0;j<4;j++)oval(285+j*45,302,16,24,'#b36d64',ink)}
    }else if(scene==='space'){
      for(let j=0;j<90;j++)oval((j*173)%620-40,((j*137)%735),1.3+.8*sin(t+j),1.3,'#eef5ff')
      oval(398,254,96,96,grad(160,190,'#9dd9ed','#27536e'));for(let j=0;j<5;j++)q(320,224+j*28,401,168+j*35,476,242+j*28,'#6aa9b855',9)
      path([-90,640,12,590,122,645,242,574,361,622,565,556,650,665,650,1050,-90,1050],'#778095');for(let j=0;j<20;j++)oval(j*83%610-25,681+j*49%330,22,6,'#444a67')
    }else{
      const city=['city','street','station','stadium'].includes(scene)
      if(city){for(let j=0;j<9;j++){const x=-75+j*78,h=126+((j*71)%220);box(x,510-h,65,h,['#6a899a','#75848d','#ae9a93'][j%3],ink,3);for(let a=0;a<4;a++)for(let b=0;b<2;b++)box(x+10+b*25,527-h+a*32,13,17,'#f0d5a8')}
        box(-100,532,740,520,grad(532,520,'#a0a1a2','#d3bb9e'));path([-80,660,630,660],null,'#f5e0af',5);
        if(scene==='stadium'){oval(270,472,258,113,'#6c9a54','#d6e3b5');oval(270,472,186,70,null,'#f4f1d5');for(let j=0;j<30;j++)oval(j*75%540,410+14*sin(j),5,8,['#e87952','#e2bc5d','#6688ae'][j%3])}
        else{for(let j=0;j<6;j++){const x=((j*150+t*45)%800)-120;box(x,565+j%2*34,95,27,['#ae514e','#e39e59','#497b8a'][j%3],ink,8);for(let d of [18,77])oval(x+d,592+j%2*34,9,9,'#3a3039',ink)}}
      }else{
        const mountain=scene==='mountain'||scene==='history', water=['river','coast'].includes(scene)
        path([-100,510,65,300,162,412,270,mountain?160:315,385,405,511,285,640,510,640,700,-100,700],mountain?'#73879a':'#6ba08c')
        if(mountain)path([190,285,270,160,340,294,290,268,267,286,248,260],'#f2f4ec')
        box(-100,512,740,550,grad(512,550,water?'#8cc0b5':'#b6c98c',water?'#dcd09a':'#836e55'))
        if(water){path([-100,533,150,520,328,566,640,527,640,718,322,646,120,665,-100,620],'#55a6bd');for(let j=0;j<15;j++){let x=(j*103+t*18)%700-60,y=553+(j*47)%80;q(x,y,x+15,y+6*sin(t*3+j),x+48,y,'#dfebdabb',2)}}
        if(scene==='temple'||scene==='history'){for(let j=0;j<5;j++){let w=245-j*34,y=410-j*46;box(270-w/2,y,w,44,'#c89c68',ink,4);for(let k=0;k<4;k++)oval(270-w/2+(k+1)*w/5,y+22,10,14,'#967053',ink)}box(237,422,66,103,'#674e44',ink,5)}
        else{palm(73,523,.72,t,false);palm(484,523,.64,t,false)}
      }
    }
  }
  function world(scene,t,u,action){
    if(scene.startsWith('farm'))return farmworld(scene,t,u,action)
    if(['home','classroom','library','workshop','lab','city','street','station','stadium','river','coast','mountain','history','temple','space'].includes(scene))return location(scene,t,u)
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
  const tags = story.style || []
  const materials = typeof makeMaterials==='function'?makeMaterials:require('./materials.js')
  const fx=materials(canvas,c,tags,S)
  const light = tags.filter(x=>['moon','gold','soft'].includes(x)).at(-1)
  const camera = tags.filter(x=>x==='wide'||x==='push').at(-1)
  const lightSide=seeded(story.title)()>.5
  function halo(x,y,r,from,to) {
    const g=c.createRadialGradient?.(x,y,0,x,y,r)
    if(!g)return
    g.addColorStop(0,from);g.addColorStop(1,to)
    box(x-r,y-r,r*2,r*2,g)
  }
  function study(scene,t) {
    // Teak window looking past the tiled roofs towards the hills.
    const dark=light==='moon', wood='#593238', edge='#ac6243'
    box(-65,-80,680,615,grad(120,400,'#be7854','#f0cb8b'))
    for(let j=0;j<26;j++)path([j*26-48,0,j*26-48,526],null,'#ffe9bf26',1)
    box(-60,503,675,28,wood);box(-60,504,675,6,edge)
    box(24,116,205,293,'#48233855',null,48)
    box(30,109,194,287,wood,'#643038',52)
    save();c.beginPath();c.roundRect(41,119,172,267,46);c.clip()
    box(40,118,175,280,grad(120,234,dark?'#173762':'#58b4cd',dark?'#7988a8':'#ffeaa8'))
    halo(117,205,96,'#fff7beee','#fff3bc00');oval(117,205,26,26,'#fff5cf')
    for(let j=0;j<4;j++){
      const x=(t*4+107*j)%340-47
      oval(x,171+j*14,42,4,'#fff7df70')
    }
    for(let j=0;j<8;j++)oval(15+j*39,306,64,32+37*Math.abs(sin(j*7)),'#5d9292')
    for(let j=0;j<5;j++){
      const x=j*54-7,y=296+j%2*14
      box(x,y,55,73,'#ffe5aa')
      path([x-8,y,x+27,y-24,x+62,y],j%2?'#a54330':'#c66435')
      box(x+20,y+11,17,21,'#25444a')
    }
    palm(189,330,.30,t,dark)
    for(let j=0;j<18;j++)oval(j*14,383,33,38+13*sin(j+t*.3),j%3?'#466b50':'#678b42')
    back()
    for(let j of [89,157])box(j,119,6,268,wood)
    for(let y of [195,288])box(39,y,177,6,wood)
    box(18,381,219,18,edge,wood,5);box(22,383,212,4,'#fcc082')
    box(239,106,275,406,'#50243650',null,9)
    box(231,95,274,407,grad(95,400,'#874631','#522930'),wood,8)
    for(let k=0;k<4;k++){
      let y=114+k*94
      box(242,y,252,85,grad(y,85,'#26162a','#673638'))
      let x=246
      for(let j=0;x<473;j++){
        const w=12+(k*5+j*47)%11,h=52+(j*43+k*25)%29
        const f=['#9d3941','#226468','#d18c39','#603453','#557c76','#384762'][(j+k*2)%6]
        save();at(x,y+83);if(j===0)c.rotate(.045)
        box(0,-h,w,h,f,'#361e28',2)
        box(2,-h+2,2,h-5,'#fff7cb44')
        for(let d of [-h+6,-h+10,-8])box(1,d,w-2,1.5,'#f1c07d')
        if(j%2)box(4,-h+16,w-8,15,'#fcd790a0',null,2)
        else oval(w/2,-h*.56,2.8,4.2,'#e4ac61')
        back();x+=w+1
      }
      box(234,y+84,268,10,edge,wood,2)
      box(236,y+84,264,2,'#f5b573')
    }
    for(let x of [228,494]){
      box(x,96,15,412,edge,wood,3);box(x+2,99,3,400,'#dc8f59')
      for(let y of [99,476])box(x-4,y,24,19,'#77412e',wood,3)
    }
    for(let j=0;j<3;j++)box(214+j*4,83+j*8,309-j*8,9,j%2?edge:'#63302a',wood,3)
    for(let j=0;j<7;j++){
      const y=531+9*j*j
      path([-80,y,630,y],null,'#65343863',1.7)
      path([-80,y+2,630,y+2],null,'#f2bb8044',1)
    }
    for(let i=0;i<4;i++){
      oval(265,661,233-i*7,61-i*2.8,['#632837','#e2a05d','#893537','#386460'][i])
    }
    for(let j=0;j<34;j++){
      const a=tau*j/34
      oval(265+198*cos(a),661+46*sin(a),5,1.7,'#f5c483',null,.25*cos(a))
    }
  }
  function lighting(scene,t,pan){
    const indoor=['home','library','classroom','lab','workshop'].includes(scene)
    const dark=['night','space'].includes(scene)||light==='moon'
    const left=indoor||lightSide
    const x=(left?110:408)-pan*.45
    if(scene==='library')study(scene,t)
    if(dark)box(-60,-80,700,1120,'#12225155')
    if(light==='gold'&&!dark)box(-55,-55,660,1100,grad(40,750,'#fd75415e','#ffbc5914'))
    if(indoor&&!tags.includes('shafts')){
      for(let j=0;j<3;j++){
        const a=51+j*52
        path([a,242,a+38,242,a+390,758,a+308,758],grad(230,530,dark?'#b0dbff46':'#fff6bc60','#ffeaad0b'))
      }
    }
    fx.environment(scene,t,x,dark)
    if(!dark && !indoor && !scene.startsWith('farm') && scene!=='forest'){
      for(let j=0;j<4;j++){
        const bx=695-((t*16+j*22)%820), by=181+12*sin(j*5)+j*6, wing=4*sin(6*t+j)
        q(bx-8,by-wing,bx-3,by-4,bx,by+1,'#3c354985',1.6)
        q(bx,by+1,bx+4,by-4,bx+8,by-wing,'#3c354985',1.6)
      }
    }
    halo(x,215,light==='soft'?390:271,dark?'#a2dbff68':'#fff0aa77','#ffefaa00')
    if(tags.includes('mist')||scene==='mountain')for(let j=0;j<3;j++){
      oval(240+145*sin(t*.23+j*3),418+j*22,390,32,'#d5ecec24')
    }
    for(let j=0;j<24;j++){
      let px=18+(j*137)%526+9*sin(t*.47+j)-pan*.55,py=172+(j*71)%356+13*cos(t*.54+j)
      const fly=tags.includes('glow')||scene==='night'
      if(fly)oval(px,py,5,5,'#fbde532a')
      oval(px,py,1.4+.6*sin(j+t),1.5,fly?'#fff29b':'#fff7d999')
    }
  }
  function framing(scene,t,pan) {
    const outdoors=['village','school','night','forest','farmgreen','river','mountain','temple','market'].includes(scene)
    if(outdoors||scene==='library'){
      for(let side of [-1,1]){
        save();at(side<0?0:540,807);c.scale(-side,1);at(-pan*side*1.26,0)
        for(let i=0;i<11;i++){
          const dx=-13+5*i,dy=-i*11
          const a=.36+i*.056+.07*sin(1.8*t+i)
          oval(dx,dy,11+i*.4,64-i*2,i%2?'#183c3cec':'#2f6250ef',null,a)
          q(dx-28,dy+30,dx,dy,dx+17,dy-26,'#b2c97560',1.6)
        }
        back()
      }
    }
    if(tags.includes('petals'))for(let j=0;j<14;j++){
      let py=(t*63+97*j)%958, px=(j*59)%530+36*sin(t*1.4+j)
      oval(px,py,3+sin(t+j),6,'#ffb7a2c0',null,j+t)
    }
    halo(265,438,611,'#130d2900','#14092266')
  }
  function person(f,x,y,k,dir,t,active,level,mood,epic,action,u) {
    const style=cast[f?'f':'m'],old=style.old,skin=style.skin,hair=style.hair
    const dress=grad(-173,135,style.dress,style.dress+'ee'),trim=style.trim
    const breath=sin(t*2.7+(f?1:3)), beat=sin(t*5.2+(f?1.8:0))
    const running=action==='run', walking=action==='walk'||running, working=['sow','plant','work'].includes(action)
    const happy=['celebrate','harvest'].includes(action), holding=['water','seed','share'].includes(action)
    const cadence=running?8.4:5.6, phase=sin(t*cadence), emphasis=Math.pow(Math.max(0,sin(t*3.7+u*PI)),1.5)
    const gesture=active?.18+.74*emphasis*clamp(level+.32):.08+.07*breath
    const crouching=['kneel','cat'].includes(action)
    const reach=working?.5+.5*sin(t*3.8+(f?2:0)):0
    const bump=walking?-Math.abs(phase)*(running?15:9):working?6+reach*8:crouching?23+5*beat:happy?-Math.max(0,beat)*8:breath*2
    const tilt=working?(f?.075:.055)+reach*.035:crouching?.12:action==='survey'||action==='think'?.045:walking?(running?.14:.07):active?.055*beat:0
    save();at(x,y);c.scale(dir*k*style.build,k*style.height)
    fx.occlusion(0,1,113,19)
    for(let i=0;i<4;i++)oval(-9-i*6,3,66+i*12,8+i*3,'#30153128')
    for(let j of [-1,1]){
      const stride=walking?sin(t*cadence+j*PI/2)*(running?30:19):working?j*6:0
      const footLift=walking?Math.max(0,sin(t*cadence+j*PI/2))*(running?23:14):0
      const X=23*j+stride
      for(const [color,w] of [[ink,24],[skin,19]])path([j*20,-49,j*26+stride*.45,-25-footLift*.4,X,-6-footLift],null,color,w)
      oval(X,-5-footLift,22,9,skin,ink);oval(X,-2-footLift,23,7,'#632f28',ink)
    }
    at(0,bump);c.rotate(tilt)
    if(f&&style.hairStyle==='braid')for(let i=0;i<7;i++)oval(-55-i+4*sin(t*2+i*.5),-185+i*16,17-i,17,hair,ink)
    if(f&&style.hairStyle==='pigtails')for(let side of [-1,1])for(let i=0;i<5;i++){
      const x=side*(58+i)+4*sin(t*2+i*.5),y=-181+i*15
      oval(x,y,13-i,15,hair,ink);if(i===4){oval(x-5,y-8,7,4,trim,ink,-.4);oval(x+5,y-8,7,4,trim,ink,.4)}
    }
    if(f&&style.hairStyle==='wave')for(let i=0;i<4;i++)oval(-54+6*sin(t*2+i*.9),-179+i*21,25-i*2,23,hair,ink)
    function arm(side){
      const a=side===1?gesture:-.2
      let ex=side*69,ey=-114-17*a,hx=side*(63+39*a),hy=-77-95*a
      if(walking){hx=side*(66+13*beat*side);hy=-70+24*beat*side}
      if(working){ex=side*68;ey=-105+reach*10;hx=side*(f?73:91);hy=-58-37*(1-reach)}
      if(action==='plant'){hx=side*(60+10*reach);hy=-38-18*(1-reach)}
      if(holding){ex=side*65;ey=-111;hx=side*37;hy=-104+5*beat}
      if(action==='share'&&side===1){hx=88+10*beat;hy=-108-12*beat}
      if(action==='receive'&&side===1){hx=83+5*beat;hy=-103+6*beat}
      if(action==='surprise'){hx=side*92;hy=-184+6*beat}
      if(action==='celebrate'){hx=side*(83+12*beat);hy=-170-24*beat}
      if(action==='rain'){hx=side*79;hy=-114-18*Math.abs(beat)}
      if(action==='think'&&side===1){hx=46;hy=-182+6*beat}
      if(action==='point'&&side===1){ex=77;ey=-137;hx=116+11*beat;hy=-161+15*beat}
      if(action==='give'||action==='receive'){ex=side*70;ey=-117;hx=side*(59+33*emphasis);hy=-113+14*beat}
      if(action==='reach'){ex=side*71;ey=-141;hx=side*(83+19*beat);hy=-150-24*emphasis}
      if(action==='read'){ex=side*66;ey=-105;hx=side*40;hy=-119+3*beat}
      if(action==='cat'||action==='kneel'){ex=side*68;ey=-90;hx=side*(82+9*beat);hy=-30+10*beat}
      // Finger and thumb silhouettes follow the wrist, with a distinct index for pointing.
      for(let [color,w] of [[ink,23],[skin,18]])path([side*42,-153,ex,ey,hx,hy],null,color,w)
      q(side*39,-155,side*52,-152,side*60,-135,dress,27)
      const angle=Math.atan2(hy-ey,hx-ex)-PI/2
      save();at(hx,hy);c.rotate(angle);oval(0,0,12,12,skin,ink)
      for(let j=0;j<4;j++){const length=(action==='point'&&side===1&&j===1)?18:7+3*emphasis;oval(-7+j*4,8+length*.32,3.1,length/2+3,skin,ink)}
      oval(10,1,4.5,7,skin,ink,-.5);back()
      if(f)q(hx-10,hy-13,hx,hy-8,hx+8,hy-14,gold,4)
      return {x:hx,y:hy}
    }
    arm(-1)
    if(style.outfit==='tunic'||style.outfit==='kurta'){
      for(let j of [-1,1])box(j*19-18,-119,36,82,style.lower,ink,9)
      path([-39,-126,39,-126,45,-58,5,-46,-45,-58],dress,ink,3)
      q(-43,-61,0,-47,43,-61,trim,5)
    }else{
      const hem=style.outfit==='skirt'?61:style.outfit==='sari'?56:50
      path([-36,-125,37,-125,hem,-32,3,-24,-hem,-32],style.lower,ink,3)
      for(let j=-2;j<=2;j++)q(j*13,-104,j*15,-53,j*(hem/3),-35,trim,1.7)
      q(-hem+3,-40,0,-27,hem-3,-40,trim,5)
    }
    box(-47,-171,94,91,dress,ink,24)
    fx.cloth()
    if(style.outfit==='sari'||style.outfit==='shawl'){
      path([-36,-166,44,-96,51,-66,26,-73,-50,-139],trim,ink)
      q(-42,-144,2,-109,45,-81,gold,3)
    }else if(style.outfit==='vest'){
      path([-45,-160,-12,-170,-8,-87,-45,-87],trim,ink,2)
      path([45,-160,12,-170,8,-87,45,-87],trim,ink,2)
      for(let j=0;j<4;j++)oval(0,-148+j*16,3.2,3.2,gold)
    }else if(style.outfit==='skirt'){
      q(-23,-168,0,-145,23,-168,trim,7);box(-45,-91,90,12,trim,ink,4)
    }else{
      q(-20,-166,0,-151,20,-166,trim,6);path([0,-151,0,-88],null,trim,3)
      for(let j=0;j<3;j++)oval(5,-141+j*16,3,3,gold)
    }
    box(-46,-166,91,84,grad(-165,89,'#13092855','#ffd78809'),null,21)
    q(-39,-139,-41,-100,-29,-86,'#fff3b53b',4)
    const hand=arm(1)
    if(action==='sow'||action==='work'){
      const a=-.32+.52*sin(t*3.8),hx=hand.x,hy=hand.y
      save();at(hx,hy);c.rotate(a);path([0,-67,0,79],null,'#6d482f',8)
      path([-31,72,27,72,20,98,-23,96],'#969f9c','#38454b',3);back()
      oval(hx,hy,11,13,skin,ink)
    }
    if(action==='seed'||action==='share'){
      const bx=action==='share'?hand.x-8:0,by=-99+4*beat
      path([bx-13,by-31,bx+13,by-31,bx+9,by-17,bx-9,by-17],'#d7a15e',ink,2)
      oval(bx,by+2,28,31,'#bf864e',ink);q(bx-20,by-6,bx,by-17,bx+20,by-6,'#795636',3)
      for(let i=0;i<6;i++)oval(bx-15+(i*11)%30,by+3+(i%2)*10,3,5,'#f5da8a',null,i*.7)
    }
    if(action==='water'){
      oval(0,-97,31,28,'#b96a45',ink);box(-17,-133,34,13,'#d58451',ink,4);oval(0,-133,19,6,'#402d35',ink)
      q(-25,-99,0,-84,25,-99,'#f1c288',4);q(-20,-80,0,-69,20,-80,'#7c4638',3)
    }
    if(action==='harvest'){
      save();at(hand.x-15,hand.y-28);c.rotate(.22+beat*.06)
      for(let i=-2;i<=2;i++){
        path([i*5,33,i*12,-46],null,'#a78327',3)
        for(let p=0;p<5;p++){oval(i*12-4,-42+p*8,5,3,'#e8bd47',ink,-.6);oval(i*12+3,-37+p*8,5,3,'#dbaa38',ink,.6)}
      }box(-16,8,32,6,'#a94b38',ink,2);back()
    }
    if(action==='read'){save();at(0,-117);c.rotate(.06*beat);path([-49,-17,-3,-25,48,-16,41,20,0,13,-42,20],'#f8e2aa',ink,2);path([0,-23,0,13],null,'#886c55',2);for(let j=0;j<3;j++){q(-40,-11+j*8,-20,-13+j*8,-6,-8+j*8,'#9c7962',1.4);q(6,-8+j*8,22,-13+j*8,39,-11+j*8,'#9c7962',1.4)}back()}
    at(0,-227+breath*2);c.rotate((active?.05*sin(t*4.5):.035*breath)+(mood==='worry'?-.08:0)+(working?.04*reach:0)+(action==='read'||crouching?.13:0))
    if(f){
      if(style.hairStyle==='bun')oval(-53,-62,32,34,hair,ink)
      else if(style.hairStyle==='wave')oval(-59,-40,36,50,hair,ink)
      else oval(-59,-42,31,39,hair,ink)
    }
    for(let j of [-1,1]){
      oval(j*72,9,14,20,skin,ink);fx.ear(j*72)
      if(f||epic)oval(j*76,27,7,10,gold,ink)
    }
    oval(0,0,style.faceWidth,style.faceHeight,grad(-57,125,style.highlight,skin),ink)
    fx.face(style,dir)
    q(-style.faceWidth+4,-9,-style.faceWidth+1,25,-style.faceWidth+22,43,'#fff1bbe0',2.8)
    if(style.headwear==='wrap'){
      oval(-5,-62,82,36,style.lower,ink,-.06)
      oval(0,-72,81,25,style.trim,ink,.14)
      oval(-4,-72,80,19,style.lower,ink,-.18)
      q(-62,-59,-1,-64,52,-88,style.trim,5)
      box(-81,-61,17,79,style.lower,ink,6)
    }else if(style.headwear==='scarf'){
      oval(-5,-53,75,40,hair,ink);box(-72,-69,144,23,trim,ink,7)
      path([-71,-49,-102,-16,-94,-66,-75,-72],trim,ink,3)
      q(-61,-59,0,-68,58,-58,style.lower,3)
    }else{
      oval(-5,-55,74,35,hair,ink)
      if(style.hairStyle==='crop'){
        for(let i=0;i<9;i++)oval(-60+i*13,-56-9*sin(i*.45),12,17,hair,ink)
      }else if(style.hairStyle==='swept')oval(-27,-50,62,28,hair,null,-.32)
      else if(style.hairStyle==='bun'){
        oval(-55,-79,30,31,hair,ink);oval(-37,-47,46,24,hair,null,-.55);oval(37,-47,44,24,hair,null,.55)
      }else if(style.hairStyle==='pigtails'){
        oval(-35,-49,44,27,hair,null,-.55);oval(35,-49,44,27,hair,null,.55);q(-2,-76,-5,-60,0,-44,style.highlight,2)
      }else if(style.hairStyle==='wave'){
        for(let i=0;i<5;i++)oval(-47+i*24,-52-10*sin(i*.8),25,24,hair,null,.17)
      }
      else{oval(-36,-43,53,26,hair,null,-.48);oval(45,-47,44,26,hair,null,.7)}
      q(-67,-61,-43,-79,-14,-74,old?'#fff3d1':'#503045',4)
      if(f)oval(11,-21,4,5,'#bb1831')
      if(epic){
        path([-66,-45,-73,-97,-32,-78,0,-130,35,-79,72,-99,63,-46],gold,ink,3)
        box(-68,-61,136,16,'#f7a529',ink,6);oval(5,-74,13,16,trim,ink)
      }
    }
    for(let j of [-1,1]){
      const X=10+j*(style.face==='broad'?32:28),Y=style.face==='long'?3:6, blink=(t+(f?1.05:2.4))%3.7<.12
      if(!blink){
        oval(X,Y,style.eyeSize,mood==='shock'?25:style.eyeSize+2,'#fff8e9',ink)
        const gaze=clamp((active?3:working?1:action==='think'?-3:5)+3*sin(t*1.8+u*3),-6,7)
        const down=action==='read'||crouching||holding?6:working?4:action==='point'?-3:1
        oval(X+gaze,Y+down,12,14,style.eye,ink);oval(X+gaze+1,Y+down,8,10,ink)
        oval(X+gaze-3,Y+down-6,4,4,'white');oval(X+gaze+4,Y+down+5,1.8,1.8,'white')
        if(style.glasses)oval(X,Y,24,25,null,ink)
      }else q(X-17,Y,X,Y+5,X+17,Y,ink,4)
      const tilt=mood==='worry'?j*8:mood==='shock'?-4:0
      q(X-16,-19-tilt,X,-31-(mood==='shock'?6:0),X+15,-19+tilt,ink,4)
      oval(j*49,31,11,5,'#d5483d55')
    }
    if(style.glasses)q(4,5,10,0,16,5,ink,3)
    q(10,16,23,22,10,24,'#973d2b',2)
    const open=active?Math.min(14,clamp(Number(level)||0)*15):0
    if(open>1){
      oval(12,46,10+open*.39,open,'#4a1426',ink)
      if(open>5)oval(12,46+open*.52,8,open*.32,'#ff8677')
    }else if(mood==='shock')oval(12,46,5,7,ink)
    else q(-3,45,12,mood==='worry'?35:58,27,45,ink,3)
    if(style.moustache)for(let j of [-1,1])oval(11+j*15,33,19,6,old?hair:'#352329',ink,j*.19)
    back()
  }
  function prop(id,t,u){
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
      fx.bloom(0,-35,150+6*sin(t*8))
      oval(0,-26,70,78,'#ffc74650');oval(0,-29,25,54,'#ff981f');oval(0,-20,13,36,'#fff997')
      box(-72,22,144,21,gold,ink,9);path([-65,43,65,43,24,79,-24,79],'#de7022',ink)
    }else if(id==='letter'){
      const p=ease((u-.12)/.62)
      box(-99,-64,198,130,'#cf9154',ink,7)
      path([-99,-62,0,18-p*158,99,-62],'#ffe5af',ink,2)
      save();at(0,24-p*99)
      box(-83,-64,166,105,'#fff8e3','#aa7146',3)
      for(let j=0;j<4;j++)q(-63,-45+j*15,-8,-42+j*15,j===3?12:60,-46+j*15,'#694338',2)
      back()
      path([-99,-62,0,7,99,-62,99,66,-99,66],grad(-62,130,'#ffd78b','#efa050'),ink,3)
      path([-99,66,0,-2,99,66],'#ffd384',ink,2)
      fx.surface('paper',-98,-60,196,124,.68)
      oval(0,10,16,16,'#b82332',ink)
    }else{
      box(-93,-76,186,152,'#c57437',ink,10);box(-81,-64,162,128,'#153f44',ink,6)
      label(story.kind==='pilot'?(story.part===1?'చిట్టి':'సీతమ్మ'):'అ ఆ',0,0,41,'#fffbce',147)
      box(32,51,36,10,'white',ink,3)
    }
    back()
  }
  function cat(t,u,letter){
    const x=265-82*(u-.5), y=664-5*Math.abs(sin(t*6)), k=1.02
    save();at(x,y);c.scale(k,k);oval(0,0,59,9,'#372b384a');q(29,-21,72,-66+18*sin(t*4),62,-84+12*sin(t*5),'#b06b42',12)
    oval(0,-26,39,24,'#dd9862',ink);for(let j of [-1,1]){const a=sin(t*6+j)*10;path([j*22,-17,j*25+a,-3],null,'#a8613d',8);oval(j*25+a,-2,10,4,'#e5b98b',ink)}
    oval(-31,-41,22,19,'#edb17b',ink);path([-48,-50,-49,-72,-29,-55],'#dd9862',ink);path([-27,-55,-13,-72,-13,-47],'#dd9862',ink);oval(-38,-44,3,5,ink);oval(-21,-44,3,5,ink);oval(-29,-35,4,3,'#703f44');for(let j of [-1,1])for(let n=0;n<2;n++)path([-30+j*6,-34+n*4,-30+j*24,-36+n*7],null,'#764d40',1.5)
    if(letter){
      at(-30,-31);c.rotate(.14*sin(t*6))
      box(-28,0,56,35,'#fff5d2',ink,2)
      path([-27,1,0,21,27,1],'#ffe3ae',ink,1.5)
      oval(0,19,5,5,'#bf3632')
    }
    back()
  }
  return function draw(row,time,u,level,caption,rowIndex=0){
    c.setTransform(S,0,0,S,0,0);c.lineCap='round';c.lineJoin='round'
    const [scene,who,shot,emotion]=row, face=shot==='face', insert=!['wide','face'].includes(shot)
    const epic=['rama','bharata'].includes(story.kind), plan=motionFor(row,rowIndex)
    const action=plan.action, progressing=ease(u), focus=plan.focus
    // A gentle planned camera move instead of the same zoom for every line.
    const dramatic=['surprise','point','think','memory','reach'].includes(action)
    const zoom=1.043+(camera==='wide'?.45:camera==='push'?1.16:1)*(face?.085:dramatic?.125:action==='survey'?.095:.055)*progressing
    const pan= (scene.startsWith('farm')?.52:1)*(face?0:focus==='f'?1:-1)*(dramatic?30:action==='walk'||action==='run'?36:16)*(progressing-.5)
    const memory=action==='memory'
    box(0,0,540,960,'#31495b')
    save();at(270,452);c.scale(zoom,zoom);at(-270+pan,-452+2*sin(time*.85))
    if(scene!=='library')world(scene,time,u,action)
    else box(-60,-60,670,1100,grad(530,530,'#bc906e','#66535a'))
    lighting(scene,time,pan)
    fx.reflection(scene,time)
    fx.focus(face,insert)
    for(let f of [true,false]){
      const gender=f?'f':'m',active=who===gender,featured=focus===gender
      if(face&&!featured)continue
      const solo=face&&featured
      let pose=action
      if(['seed','water','share','walk','run','think','surprise','point','give','reach','read','kneel','cat','memory'].includes(action)&&!featured)pose=action==='share'||action==='give'?'receive':'listen'
      if(action==='sow'&&f)pose='plant'
      if(action==='speak'&&!active)pose='listen'
      const walk=['walk','run'].includes(pose)?(progressing-.5)*(pose==='run'?120:78)*(f?1:-1):0
      const step=['work','sow','plant'].includes(pose)?(f?-15:15):0
      const layout=solo?263:action==='cat'?(f?123:393):(featured?(f?164:366):(f?126:408))
      const depth=featured?1.075:.91
      person(f,layout+walk+step,solo?787:featured?682:651,solo?(cast[gender].child?2.02:1.76):(f?1.04:1.12)*depth,
        f?1:-1,time+(f?.14:0),active,level,active||who==='n'?emotion:(action==='surprise'?'shock':'calm'),epic,pose,u)
    }
    if(action==='cat'&&!face)cat(time,u,/ఉత్తర|కవరు/.test(row[4]))
    if(memory){c.globalAlpha=.20+.12*(1-progressing);box(-50,-50,640,1060,'#f6cf83');c.globalAlpha=1;for(let j=0;j<5;j++){const y=((time*84+j*181)%940);path([-30,y,570,y],null,'#fff0c22b',2)}}
    // Foreground action accents are contextual, short and never cover the text.
    if(scene==='farmrain')for(let j=0;j<38;j++){
      const x=(j*73+time*33)%560,y=132+(j*103+time*480)%650
      path([x,y,x-8,y+23],null,'#d8f5fc83',1.6)
    }
    if(action==='sow'&&!face)for(let j=0;j<10;j++){
      const p=(time*.68+j*.12)%1,x=220+(j%2?1:-1)*(p*36+j*3),y=625+55*p-28*sin(p*PI)
      oval(x,y,2.8,4.4,'#d4a652',null,p*4)
    }
    framing(scene,time,pan)
    if(insert){
      const opacity=Math.min(1,time<1?1:u*10,(1-u)*9)
      c.globalAlpha=opacity;box(-30,-30,600,1020,'#120e2885');prop(shot,time,u);c.globalAlpha=1
    }
    back()
    fx.tone()
    const previous=story.rows?.[rowIndex-1]?.line?.[0]
    if(previous&&previous!==scene&&u<.08){
      c.globalAlpha=.48*(1-ease(u/.12));box(0,0,540,960,memory?'#ead09a':'#17283d');c.globalAlpha=1
    }
    box(0,0,540,156,grad(0,156,'#080c31af','#080c3100'))
    if(rowIndex===0){
      box(0,0,540,177,grad(0,176,'#160f29d4','#110c2700'))
      c.shadowColor='#211128';c.shadowBlur=S*4;c.shadowOffsetY=2*S
      label(story.title,260,91,33,'#fff4ce',421)
      c.shadowBlur=0;c.shadowOffsetY=0
    }
    if(!caption)return
    box(0,679,540,281,grad(679,218,'#10142a00','#10142aeb'))

    const phrase=caption.trim().split(/\s+/).join(' ')
    const words=phrase.split(' ')
    const key=words.reduce((k,w,i)=>w.length>words[k].length?i:k,0)
    let size=33
    do {c.font='bold '+size--+'px "'+font+'"'} while(c.measureText(phrase).width>415 && size>12)
    const space=c.measureText(' ').width
    const widths=words.map(w=>c.measureText(w).width)
    const width=widths.reduce((a,b)=>a+b,0)+space*(words.length-1)
    box(249-Math.min(211,width/2)-18,738,Math.min(422,width)+36,76,'#110e23de',null,16)
    if(width>419){label(phrase,249,777,28,'white',419);return}
    let left=249-width/2
    c.textAlign='left'; c.textBaseline='middle'
    words.forEach((word,i)=>{
      c.fillStyle=i===key?'#ffab42':'#fff'
      c.fillText(word,left,777)
      left+=widths[i]+space
    })

  }
}
if(typeof module!=='undefined'){
  module.exports=makeStage
  module.exports.castFor=castFor
  module.exports.motionFor=motionFor
}
