import * as T from 'three'
import {PI,clamp,rand,paint} from './stage.js'

export function night(w,g){
 const wood=w.mat(0x906046,'oak'),trim=0x372f30
 w.box(0,.003,.22,4,.014,2.34,w.mat(0xc4bfb5,'rug'),g)
 w.box(-.38,.65,-2.01,1.81,1.3,.12,wood,g)
 for(let k=0;k<3;k++){
  w.box(1,.155+k*.26,-.884,.59,.23,.036,wood,g)
  w.box(1,.18+k*.26,-.852,.21,.028,.046,0xc29558,g)
 }
 w.box(-.33,1.66,-3.34,2.6,1.94,.14,trim,g)
 const skyline=paint(512,384,(c,W,H)=>{
  const gradient=c.createLinearGradient(0,0,0,H)
  gradient.addColorStop(0,'#081326');gradient.addColorStop(1,'#6286a5')
  c.fillStyle=gradient;c.fillRect(0,0,W,H)
  for(let x=0;x<W;x+=64){
   const y=75+rand()*180
   c.fillStyle='#0f2336';c.fillRect(x,y,62,H)
   for(let j=0;j<12;j++)for(let k=0;k<3;k++){
    c.fillStyle=rand()<.12?'#ffc384':'#1b3344'
    c.fillRect(x+k*18+7,y+j*23+11,10,14)
   }
  }
  for(let i=0;i<410;i++){c.fillStyle='#caf3ff55';c.fillRect(rand()*W,rand()*H,1,rand()*16)}
 })
 w.pic(-.33,1.66,-3.255,2.5,1.84,skyline,g)
 w.box(-.33,1.66,-3.21,.066,1.86,.08,trim,g)
 w.box(-.33,.72,-3.15,2.82,.08,.36,wood,g)
 for(const side of [-1,1]){
  for(let i=0;i<9;i++)w.cyl(-.33+side*(1.39-i*.068),1.39,-3.07+.034*Math.sin(i*3),.072,2.56,w.mat(i%2?0x465267:0x354455,'fabric'),g)
 }
 w.light(-.48,1.88,-2.77,0x69acff,4.6,5)
 w.glow(1.13,1.31,-1.27,1.33,0xffad55,.54)
 w.shadow(-.38,-.8,3.65,4.32,.02)
 w.shadow(.98,-1.12,1.28,1.62,.026)
 w.shadow(1.12,-1.39,.39,.44,.842)
 w.box(-2.51,1.22,-2.95,1.24,2.44,.86,wood,g)
 for(const x of [-2.82,-2.2]){
  w.box(x,1.24,-2.49,.59,2.22,.06,trim,g)
  w.box(x,1.24,-2.448,.52,2.15,.04,wood,g)
  w.box(x+(x<-2.5?.21:-.21),1.28,-2.396,.035,.37,.045,0x957643,g)
 }
 w.seal(-.98,.78,-1.34,.42,.84)
}
export function dissolve(w,hand){
 const columns=paint(512,1024,c=>{
  c.font='bold 24px monospace'
  const rows=['217','0x019','i++','-1','404','02:17','7/7','x+y','01101','NULL','A[0]','sin(t)','2²=4','888','x→0']
  for(let i=0;i<6;i++)for(let j=0;j<37;j++){
   c.fillStyle=rand()<.13?'#e6ffcc':'#52ec96'
   c.globalAlpha=.24+.76*rand();c.fillText(rows[Math.floor(rand()*rows.length)],i*86,j*29,80)
  }
 })
 columns.wrapT=T.RepeatWrapping
 const m=new T.MeshBasicMaterial({map:columns,transparent:true,depthWrite:false,opacity:.52,side:T.DoubleSide})
 const curtains=w.group()
 for(let i=0;i<11;i++){
  const side=i%2?1:-1
  const sheet=w.mesh(w.geom.plane,m,side*(3+rand()*5),0,-4-i*1.5,curtains)
  sheet.scale.set(4.2,11,1);sheet.rotation.y=-side*.46
 }
 w.batch(curtains)
 w.light(-1,1.3,-3.9,0xa6ffcf,4,4)
 w.batch(hand)
 const shape=hand.children[0].geometry.attributes.position
 const n=w.level*680,points=new T.BufferGeometry(),xyz=new T.BufferAttribute(new Float32Array(n*3),3)
 points.setAttribute('position',xyz)
 const dust=new T.Points(points,new T.PointsMaterial({size:.022,color:0xb9ffcb,transparent:true,depthWrite:false}))
 dust.frustumCulled=false;dust.position.copy(hand.position);w.root.add(dust)
 w.perFrame.push((t,dt,cam,s)=>{
  const f=clamp((s.age-2.2)/2.45)
  columns.offset.y=t*.061
  hand.scale.setScalar(1-f*f);hand.visible=f<1
  dust.visible=f>0&&f<1;dust.material.opacity=Math.min(1,f*6)*(1-f*f)
  if(dust.visible)for(let i=0;i<n;i++){
   const j=(i*71)%shape.count,k=f*f*(1+i%17*.19)
   xyz.setXYZ(i,shape.getX(j)+Math.sin(i*43)*k,shape.getY(j)+k*(.32+Math.cos(i*5)),shape.getZ(j)+k*Math.sin(i*107))
  }
  xyz.needsUpdate=true
  m.opacity=.57*(1-f)
  w.scene.background.setRGB(.006*(1-f),.046*(1-f),.034*(1-f))
 })
}
