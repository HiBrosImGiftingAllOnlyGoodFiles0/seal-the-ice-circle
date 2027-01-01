import {morningSea,foldedBoat} from './dawn.js'
import {night,dissolve} from './memories.js'
import * as T from 'three'
import {PI, label, paint, clamp, rand} from './stage.js'
import {outSky} from './north.js'
import {buoyLane} from './branches.js'

const stone=0x7d8c8a, trim=0x36494b, warm=0xa3805d, amber=0xf2ae55
const appearance=(w,bg=0x152331,ambient=0x92b3cd,intensity=1.25)=>{
 w.scene.background=new T.Color(bg)
 w.root.add(new T.HemisphereLight(ambient,0x443328,intensity))
}
const sign=(w,text,x,y,z,width=.7,fg='#d9eee5',bg='#142327')=>w.pic(x,y,z,width,width*.375,label(text,bg,fg))
function room(w,width=7,depth=7,red=false,bed=false){
 appearance(w,0x071316,red?0xb47968:0xb1c7d7,red?.88:1.42)
 const group=w.group(), wall=w.mat(stone,'wall',[3,1]), floor=bed?w.mat(0x92775f,'boards',[3,4]):w.mat(0x83918b,'tile',[4,4],19)
 w.box(0,-.08,0,width,.15,depth,floor,group)
 w.box(0,2.91,0,width,.22,depth,trim,group)
 for(const s of [-1,1]){
  w.box(s*width/2,1.4,0,.16,2.8,depth,wall,group)
  w.box(0,1.4,s*depth/2,width,2.8,.16,wall,group)
  w.box(s*(width/2-.11),.16,0,.055,.30,depth,trim,group)
 }
 if(!red&&!bed){
  w.box(0,2.78,-.54,1.18,.045,.26,w.lit(0xdde8d5),group)
  w.light(0,2.6,-.4,0xc6e9e6,10,7)
 }
 w.batch(group)
}
function workbench(w,y=.82,color=warm){
 const g=w.group()
 w.box(0,y,-1.78,4.65,.12,.81,w.mat(color,'oak',[3,1],22),g)
 for(const x of [-2.09,2.09])w.box(x,y/2,-1.8,.36,y,.75,trim,g)
 w.obstacle(0,-1.78,4.65,.83)
 return g
}
export function decorateHome(w,area){
 if(area==='archive'){
  sign(w,'0.1.9',.75,1.7,-2.03,.50)
  w.seal(3.58,.035,-.65,.50)
  const key=w.group(3.81,.047,-.49)
  w.box(.043,0,0,.13,.025,.019,amber,key)
  w.box(.103,0,.017,.023,.025,.052,amber,key)
  const loop=w.mesh(new T.TorusGeometry(.039,.010,8,16),amber,0,0,0,key)
  loop.rotation.x=PI/2
  w.perFrame.push((_,__,___,s)=>{key.visible=s.id==='memoryKey'})
 }else{
  w.root.traverse(mesh=>{
   if(mesh.isMesh&&mesh.material?.color&&!mesh.material.isMeshBasicMaterial)mesh.material.color.multiplyScalar(.985)
  })
  const statue=w.seal(2.08,1.37,-2.03,.40,PI*.1)
  statue.traverse(m=>{if(m.isMesh)m.material=w.mat(0x221c23,'steel',1,76)})
  w.mesh(w.geom.spot,w.lit(0xa83043),2.09,1.55,-1.84).scale.set(.035,.058,.028)
  w.glow(2.09,1.55,-1.82,.25,0xff2a53,.65)
  for(let i=0;i<28;i++)w.box(rand()*8-3,.025,rand()*3-.9,.04+rand()*.13,.03,.08,0x201e20).rotation.y=i
  w.scene.fog=new T.FogExp2(0x2b272c,.09)
 }
}
export function epilogueScene(w,area){
 if(area==='bedroom'){
  room(w,7,7,false,true)
  const g=w.group();night(w,g)
  w.box(-.38,.30,-.8,1.68,.51,2.31,w.mat(warm,'oak'),g)
  w.box(-.38,.62,-.8,1.71,.22,2.25,w.mat(0xc2bfab,'fabric'),g)
  w.prop('pillow',-.38,.73,-1.49,1.55,-.05,g)
  w.prop('blanket',-.38,.74,-.45,1.12,0,g)
  w.box(1,.42,-1.23,.65,.84,.67,w.mat(warm,'oak'),g)
  const phone=w.group(.87,.86,-1.12)
  w.box(0,0,0,.17,.031,.32,0x131e28,phone)
  w.box(0,.018,0,.14,.006,.27,w.lit(0x164343),phone)
  const battery=sign(w,'10%',0,.022,0,.131,'#ffe8ae','#164343')
  phone.add(battery);battery.rotation.x=-PI/2
  const glow=w.glow(.87,.924,-1.12,.65,0x47eddb,.47)
  w.perFrame.push((t,_,cam,s)=>{
   const f=s.id==='sleepFire'?clamp(s.age*1.32):0
   phone.position.set(.87-f*1.22,.86+.36*Math.sin(f*PI)-.16*f,-1.12-f*.37)
   glow.material.opacity=(.39+.13*Math.sin(t*3))*(1-f)
  })
  w.line([[.88,.86,-1.29],[.98,.85,-1.48],[1.2,.41,-1.53],[1.25,.08,-1.67]],.012,trim,g)
  w.cyl(1.13,1.08,-1.42,.029,.47,trim,g)
  w.ball(1.13,1.31,-1.42,.23,.15,.23,w.lit(0xffc87e),g)
  w.light(1.11,1.32,-1.29,0xffb775,5,3.9)
  w.batch(g)
  view(w,[1.52,1.55,1.63],[.12,.90,-1.04])
 }else if(area.startsWith('landing')){
  room(w)
  const number=area.slice(-2)
  const g=w.group()
  w.box(0,1.12,-3.30,1.53,2.21,.19,w.mat(0x546166,'steel'),g)
  w.box(0,1.14,-3.18,.017,2.03,.05,0x202c31,g)
  w.box(.98,1.16,-3.19,.18,.29,.12,amber,g)
  w.box(2.05,1.30,-2.52,.87,.37,.29,0xb16f39,g)
  w.box(2.05,1.40,-2.35,.6,.037,.04,0x332323,g)
  sign(w,number,0,2.46,-3.09,.69)
  sign(w,'217',2.05,1.29,-2.354,.34)
  for(let s=0;s<9;s++)w.box(-2.59,.103*(s+1),-1.81-s*.154,1.03,.206*(s+1),.169,stone,g)
  w.line([[-3.13,.86,-1.72],[-3.13,1.88,-3.05]],.035,amber,g)
  w.batch(g)
 }else if(area==='cabin'){
  room(w,2.6,3.25)
  const g=w.group()
  w.box(0,1.45,-1.51,1.42,2.21,.16,w.mat(0x4f6264,'steel'),g)
  w.box(0,1.45,-1.401,.019,2.21,.012,0x24272a,g)
  w.box(.85,1.43,-1.47,.28,.53,.2,trim,g)
  for(let i=0;i<9;i++)w.box(.85+(i%3-1)*.063,1.44+(.08*(1-Math.floor(i/3))),-1.35,.041,.038,.026,amber,g)
  const screen=sign(w,'0 1 9',0,2.49,-1.37,.78)
  const zero=sign(w,'0 0',0,2.49,-1.36,.78)
  w.perFrame.push((_,__,___,s)=>{zero.visible=s.id==='liftZero'&&s.age>2;screen.visible=!zero.visible})
  w.batch(g)
 }else if(area==='dispatch'){
  room(w)
  const g=workbench(w)
  for(const x of [-2.38,2.38]){
   w.box(x,1.25,-2.91,1.1,2.49,.53,w.mat(0x72837d,'steel'),g)
   for(let row=0;row<6;row++){
    w.box(x,.30+row*.38,-2.62,1.01,.221,.048,trim,g)
    for(let i=0;i<7;i++)w.box(x-.38+i*.126,.30+row*.38,-2.58,.062,.065,.036,i===row?0xd08b46:stone,g)
   }
  }
  w.box(-1.48,1,-1.72,.62,.24,.39,trim,g)
  w.cyl(-1.23,1.32,-1.77,.015,.63,stone,g)
  for(const x of [-1.64,-1.48,-1.32])w.box(x,1.13,-1.66,.091,.044,.099,amber,g)
  w.box(1.38,.91,-1.72,.64,.047,.42,0x785836,g)
  w.box(1.38,.941,-1.72,.61,.02,.39,0xd8d3bd,g)
  for(let i=0;i<6;i++)w.box(1.38,.954,-1.85+i*.053,.47,.005,.011,0x778278,g)
  w.box(0,1.54,-2.98,1.9,1.35,.26,w.mat(stone,'steel'),g)
  const waveform=paint(512,260,c=>{
   c.fillStyle='#062427';c.fillRect(0,0,512,260)
   c.strokeStyle='#347473';c.lineWidth=1
   for(let i=0;i<520;i+=24){c.beginPath();c.moveTo(i,0);c.lineTo(i,260);c.stroke()}
   for(let i=0;i<260;i+=23){c.beginPath();c.moveTo(0,i);c.lineTo(512,i);c.stroke()}
  })
  const screen=w.pic(0,1.54,-2.837,1.76,1.16,waveform)
  const trace=new T.Line(new T.BufferGeometry(),new T.LineBasicMaterial({color:0x7ffff0}))
  const coord=new T.Float32BufferAttribute(new Float32Array(128*3),3)
  trace.geometry.setAttribute('position',coord); trace.frustumCulled=false;screen.add(trace);trace.position.z=.003
  w.perFrame.push(t=>{for(let i=0;i<128;i++)coord.setXYZ(i,i/127-.5,.38*Math.sin(i*1.43-t*7)*Math.pow(Math.sin(i*.107+t),8),0);coord.needsUpdate=true})
  sign(w,'02:17',0,2.42,-2.836,.76)
  w.batch(g)
 }else if(area==='lab'){
  room(w,7,7,true)
  const g=workbench(w)
  for(const x of [-2.36,2.36]){
   w.box(x,2.18,-3.23,.31,.43,.18,w.lit(0xf5482d),g)
   w.glow(x,2.16,-3.09,1.2,0xfa5624,.5)
   w.light(x,2.13,-2.95,0xff4927,8,6)
   w.line([[x,2.4,-3.24],[x,2.63,-3.26],[x,2.68,-.80]],.024,trim,g)
  }
  w.box(0,1.80,-3.23,2.73,1.61,.14,trim,g)
  const photo=new T.TextureLoader().load(PHOTO_DATA)
  photo.colorSpace=T.SRGBColorSpace
  const image=w.pic(0,1.80,-3.145,2.52,1.42,photo)
  const water=w.pic(0,1.8,-3.134,2.52,1.42,paint(32,32,c=>{c.fillStyle='#244b62';c.fillRect(0,0,32,32)}))
  water.material.transparent=true
  w.box(-1.69,.92,-1.76,.72,.09,.53,stone,g)
  w.box(-1.92,1.28,-1.99,.04,.74,.075,w.mat(stone,'steel'),g)
  w.box(-1.68,1.51,-1.79,.45,.24,.42,trim,g)
  w.cyl(-1.68,1.33,-1.76,.12,.17,trim,g)
  for(const x of [1.16,1.92]){
   w.box(x,.92,-1.71,.67,.089,.50,w.mat(0x77705c,'steel'),g)
   w.box(x,.97,-1.71,.584,.015,.401,0x425d62,g)
  }
  w.box(0,1.01,-1.66,.62,.31,.32,trim,g)
  const call=w.box(.195,1.01,-1.473,.092,.093,.062,w.lit(0x545b36))
  const light=w.light(0,1.77,-2.96,0x7abeda,0,4.5)
  w.perFrame.push((_,__,___,s)=>{
   const print=s.id==='callHome'||s.id==='fifthPhoto'
   const shown=print?clamp(s.age/3.3):s.id==='develop'?.48:s.id==='focus'?.21:0
   image.visible=shown>0;image.material.color.setScalar(shown)
   water.visible=print;water.material.opacity=s.id==='fifthPhoto'?.29*(1-clamp(s.age/3)):.34*shown
   call.material.color.set(s.id==='callHome'&&s.age>=3.4?0x70f1b5:0x545b36)
   light.intensity=shown*(s.id==='fifthPhoto'?11:6)
   if(s.id==='fifthPhoto'){
    light.color.set(0xffce86)
    const t=clamp(s.age/4)
    s.cameraTarget=[0,1.58+t*.24,-.44-t*.72]
   }
  })
  w.batch(g)
 }else if(area==='paper'){
  appearance(w,0x12332c,0x9de9a0,1.7)
  const g=w.group()
  for(let i=0;i<80;i++){
   const x=rand()*20-10,y=rand()*14-5,z=-2-rand()*23
   w.box(x,y,z,.12+rand()*.7,.035,.10,w.lit(i%2?0x489e62:0x9dc77a),g)
  }
  w.batch(g)
  const paper=w.pic(0,1.72,-2.25,2,1.35,paint(512,320,c=>{
    c.fillStyle='#d2c5aa';c.fillRect(0,0,512,320)
    c.fillStyle='#36504b';c.fillRect(20,22,472,276)
    for(let i=0;i<48;i++){c.fillStyle=i%3?'#153a3e':'#a2a579';c.fillRect(28+rand()*445,45+rand()*230,8+rand()*24,8+rand()*46)}
  }))
  const hand=w.group(0,-.09,-5.1)
  w.ball(0,0,0,.48,.68,.20,0xd4b3a0,hand)
  for(let i=0;i<4;i++)w.ball((i-1.5)*.26,.73- Math.abs(i-1.5)*.12,0,.13,.47,.12,0xd4b3a0,hand).rotation.z=(i-1.5)*-.15
  w.ball(-.52,.15,.04,.15,.39,.13,0xcdb19e,hand).rotation.z=.62
  dissolve(w,hand)
  w.perFrame.push((t,_,cam,s)=>{
   const p=clamp(s.age/3)
   g.visible=s.age<4.3
   paper.rotation.x=p*1.5;paper.position.y=1.72-p*3
   g.rotation.z=.11*Math.sin(t*.53)
   cam.position.set(0,1.60,1.1-p*2.8);cam.lookAt(0,.75,-4.5)
  })
 }else if(area==='ruby'){
  room(w,5,5)
  const stoneSeal=w.seal(0,.88,-.94,1.25,PI*.1)
  stoneSeal.traverse(m=>{if(m.isMesh)m.material=w.mat(0x24202e,'steel',1,92)})
  w.box(0,.43,-.91,1.68,.85,.88,w.mat(0x574232,'char'))
  w.mesh(w.geom.spot,w.lit(0xbb1948),.09,1.23,-.33).scale.set(.118,.19,.12)
  w.glow(.09,1.23,-.29,1.2,0xd42340,.89)
  w.light(.09,1.23,-.23,0xff1934,2,4)
  view(w,[1.13,1.65,1.27],[0,1.11,-.94])
 }else if(['shore','crossing','dawn','echo'].includes(area)){
  if(area!=='dawn')outSky(w,true)
  else appearance(w,0xd69478,0xffd9ab,2.0)
  if(area!=='dawn')w.box(0,-.12,-5,60,.14,110,w.mat(area==='dawn'?0x7b899e:0x526985,'sea',[9,19],70))
  const boat=foldedBoat(w)
  const pup=w.seal(-.8,-.155,-.89,.82,.52)
  if(area==='echo')w.seal(1.12,-.175,-2.49,.89,1.2,w.root,true)
  const markers=[[-1,-2.7],[1,-5.5],[0,-8.5]].map(([x,z])=>{
   const buoy=w.group(x*1.48,.09,z)
   w.cyl(0,0,0,.27,.13,trim,buoy);w.cyl(0,.32,0,.059,.66,stone,buoy)
   const lamp=w.ball(0,.69,0,.108,.141,.108,0xffbb4f,buoy)
   lamp.material=new T.MeshBasicMaterial({color:amber})
   return {buoy,lamp}
  })
  w.perFrame.push((t,_,cam,s)=>{
   const index=['relayLeft','relayRight','relayCenter'].indexOf(s.id)
   let z=area==='crossing'?-Math.max(0,index)*2.86-clamp(s.age/2)*1.47:area==='dawn'||area==='echo'?.4-Math.min(30,s.age)*.18:.33
   boat.position.set((s.laneVisual||0)*1.48,-.024+.019*Math.sin(t*2.2),z)
   boat.rotation.z=.08*Math.sin(t*1.88)
   for(const [i,{buoy,lamp}] of markers.entries()){
    buoy.position.y=.09+.022*Math.sin(t*1.8+i)
    lamp.material.color.set(i<index?0x73e1cf: i===index?0xffc455:0x3e6066)
    buoy.visible=area==='crossing'||area==='echo'
   }
   pup.position.y=-.165+.02*Math.sin(t*2)
   if(area==='dawn'){
    const progress=1-Math.exp(-s.age*.28)
    pup.position.set(-1.05-progress*1.35,-.165+.023*Math.sin(t*2),z-.21-3.4*progress)
    pup.rotation.y=.72+progress*2.65
    cam.position.set(.26,1.04,z+3.02);cam.lookAt(-.24,.34,z-2.02)
    return
   }
   cam.position.set(0,1.28,z+2.58);cam.lookAt(0,.32,z-3.1)
  })
  if(area==='dawn')morningSea(w,pup,boat)
 }
}
function view(w,eye,target){
 w.perFrame.push((_,__,cam)=>{cam.position.set(...eye);cam.lookAt(...target)})
}
