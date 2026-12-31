import {livedIn} from './lived.js'
import {collapse,reflections} from './physical.js'
import {dress} from './dressing.js'
import * as T from 'three'
import {rand,clamp,PI,sin,cos,v,label,paint} from './stage.js'
import {inferno} from './inferno.js'
function fjord(seed){
 return paint(512,384,(c,w,h)=>{
  let sky=c.createLinearGradient(0,0,0,h)
  sky.addColorStop(0,seed%2?'#142844':'#114862');sky.addColorStop(.57,seed%2?'#c88163':'#b7c6b3');sky.addColorStop(1,'#243749');c.fillStyle=sky;c.fillRect(0,0,w,h)
  c.fillStyle='#ffe5b9';c.beginPath();c.arc(336+sin(seed)*90,128,47,0,PI*2);c.fill()
  for(let k=0;k<4;k++){
   c.fillStyle=['#587586','#3e556a','#273b52','#17293e'][k]
   c.beginPath();c.moveTo(0,h)
   for(let x=0;x<560;x+=22)c.lineTo(x,145+k*53+sin(x*.019+seed+k)*50+rand()*28)
   c.lineTo(530,h);c.fill()
  }
  for(let i=0;i<120;i++){c.fillStyle='#ecd7b52d';c.fillRect(rand()*512,270+rand()*115,rand()*51,rand()*3)}
 })
}
function windowPane(w,g,x,z,width){
 const pane=paint(512,448,(c,a,b)=>{
  let sky=c.createLinearGradient(0,0,0,400);sky.addColorStop(0,'#15335b');sky.addColorStop(1,'#b3d2da');c.fillStyle=sky;c.fillRect(0,0,a,b)
  for(let k=0;k<10;k++){
   let x=k*65-35,y=rand()*180+120;c.fillStyle=k%2?'#264862':'#395770';c.fillRect(x,y,69,448)
   for(let j=0;j<8;j++)for(let i=0;i<3;i++){c.fillStyle=rand()<.26?'#e9c791':'#162d47';c.fillRect(x+i*18+6,y+10+j*26,12,15)}
  }
  for(let i=0;i<1250;i++){c.fillStyle=rand()<.4?'#d4f5ff7d':'#08253344';c.fillRect(rand()*512,rand()*448,rand()*2.8,rand()*14)}
 })
 w.box(x,1.59,z,width+.19,1.65,.11,0x392d2a,g)
 w.pic(x,1.59,z+.065,width,1.48,pane,g)
 for(let i=-1;i<=1;i++)w.box(x+i*width*.46,1.59,z+.093,.047,1.5,.06,0x896f57,g)
 w.box(x,1.92,z+.10,width,.047,.05,0x675441,g)
 w.box(x,.83,z+.12,width+.32,.075,.32,0xdac8ae,g)
 for(let side of [-1,1])for(let j=0;j<8;j++)w.cyl(x+side*(width*.5+.09-j*.052),1.46,z+.2+.037*sin(j*3),.053,2.02,w.mat(j%2?0x426172:0x5e7981),g)
 w.glow(x,1.56,z+.22,3,0x6dbafa,.26,g)
}
export function home(w,burning,ruins=false){
 const s=w.scene,g=w.group(),wood=w.mat(0xdebda3,'oak',1),dark=w.mat(0x765446,'oak'),brass=w.mat(0xd4a667,'',1,45),metal=w.mat(0xb3c3cc,'steel',1,63),iron=0x253342
 const wall=ruins?w.mat(0x998984,"char",[2,1]):w.mat(0xb6c2bf,'wall',[2,1]),tile=w.mat(0xe0f5fa,'tile',[1.6,1]),trim=0xe3cfaf
 s.background=new T.Color(0x203549);s.fog=new T.FogExp2(burning?0x794330:0x4f6b77,burning?.132:.034)
 const ambient=new T.HemisphereLight(burning?0xffc099:0xe3f2ff,burning?0x824531:0xbba798,burning?1.21:1.54);s.add(ambient)
 const b=(x,y,z,a,h,d,m)=>w.box(x,y,z,a,h,d,m,g)
 const solid=(x,y,z,a,h,d,m)=>{w.obstacle(x,z,a,d);w.shadow(x,z,a*2.25,d*2.43,.018,g);return b(x,y,z,a,h,d,m)}
 function room(x,z,a,d,tiled=false){
  b(x,-.06,z,a,.12,d,tiled?tile:w.mat(ruins?0x645853:0xffebde,'boards',[a/2.8,d/1.6],28))
  b(x,2.75,z,a+.05,.14,d+.05,burning||ruins?w.mat(0xffffff,"char",3):0xe2ddcf)
 }
 room(-4.8,0,3.6,3.6);room(-2.1,0,1.8,1.2);room(2.1,0,6.6,4.8);room(3,4.8,2.4,4.8);room(5.4,4.8,2.4,2.4,true)
 function panel(x,z,len,side=false,m=wall){
  const dx=side?.12:len,dz=side?len:.12
  b(x,1.4,z,dx,2.8,dz,m);w.obstacle(x,z,dx,dz)
  b(x,.08,z,dx+.04,.16,dz+.04,dark);b(x,2.61,z,dx+.04,.12,dz+.04,trim)
 }
 panel(-6.6,0,3.6,true);panel(-4.8,-1.8,3.6);panel(-4.8,1.8,3.6)
 for(const x of [-3,-1.2]){panel(x,-1.2,1.2,true);panel(x,1.2,1.2,true);b(x,2.53,0,.19,.54,1.2,wall)}
 panel(-2.1,-.6,1.8);panel(-2.1,.6,1.8)
 panel(2.1,-2.4,6.6,false,burning?w.mat(0xb9a695,"char",2):wall);panel(5.4,0,4.8,true);panel(-1.2,-2.1,.6,true);panel(-1.2,2.1,.6,true)
 panel(.3,2.4,3);panel(4.8,2.4,1.2)
 panel(1.8,3.3,1.8,true);panel(1.8,6.3,1.8,true)
 room(.6,4.8,2.4,2.4,true)
 panel(.6,3.6,2.4,false,tile);panel(.6,6,2.4,false,tile);panel(-.6,4.8,2.4,true,tile)
 w.prop('toilet',-.15,0,4.11,.91,PI/2,g);w.obstacle(-.15,4.11,.73,.63)
 w.prop('sink',-.16,0,5.39,1,PI/2,g);w.obstacle(-.16,5.39,.66,.72)
 b(-.528,1.66,5.39,.06,.94,.83,metal);b(-.489,1.66,5.39,.028,.85,.74,0x70959e)
 w.ball(.58,2.56,4.77,.18,.07,.18,w.lit(0xe2efec),g)
 panel(3,7.2,2.4)
 panel(4.2,3.3,1.8,true);panel(4.2,6.3,1.8,true)
 panel(5.4,3.6,2.4,false,tile);panel(5.4,6,2.4,false,tile);panel(6.6,4.8,2.4,true,tile)
 function mark(){return [g.children.length,w.root.children.length,w.blocks.length]}
 function shift([a,b,c],x,z,sx=1,sz=1){
   const left=g.children.slice(a),right=w.root.children.slice(b)
   for(const o of [...left,...right]){o.position.x=o.position.x*sx+x;o.position.z=o.position.z*sz+z;o.scale.x*=sx;o.scale.z*=sz}
   for(const q of w.blocks.slice(c)){q[0]=q[0]*sx+x;q[1]=q[1]*sx+x;q[2]=q[2]*sz+z;q[3]=q[3]*sz+z}
 }
 const door=w.group(-3,0,-.59)
 w.box(0,1.14,.584,.087,2.25,1.16,wood,door)
 for(let i=0;i<2;i++)for(let j=0;j<2;j++)w.box(0,.61+i*1.04,.37+j*.54,.11,.87,.44,dark,door)
 w.box(0,1.04,1.15,.26,.053,.075,brass,door)
 const hall=mark()
 b(2.2,1.17,5.76,1.51,2.34,.16,dark);b(2.2,1.15,5.65,1.27,2.27,.08,wood)
 for(let i=0;i<3;i++)b(2.2,.42+i*.72,5.60,1.02,.55,.04,dark)
 b(2.67,1.08,5.52,.2,.045,.15,brass);w.pic(2.2,1.66,5.57,.31,.12,label('217','#aa7946','#ffeeca',114),g,PI)
 for(let i=0;i<8;i++){const m=w.mesh(new T.TorusGeometry(.044,.011,5,12),brass,1.44+i*.061,1.38-.09*sin(i*PI/7),5.49-g.position.z,g);m.rotation.x=i%2*1.12}
 b(2.2,.009,4.88,1.6,.014,.82,w.mat(0xeac7a3,'rug'))
 shift(hall,.8,1.4)
 for(let x of [-5.1,1.7,3,5.4]){
   let z=x<0?-.19:x<2?.24:x<4?4.31:4.94
   w.cyl(x,2.63,z,.014,.4,iron,g);w.mesh(new T.CylinderGeometry(.11,.32,.24,26,1,true),brass,x,2.4,z,g)
   w.ball(x,2.29,z,.14,.095,.14,w.lit(burning?0xfe8536:0xffe2ad),g)
   w.glow(x,2.24,z,1.86,0xffb768,.44,g)
   if(x>0)w.light(x,2.22,z,x>4?0x96e6ff:0xffc58a,burning?1.6:x<2?4.65:3.15,4.6)
 }
 const bedroom=mark()
 // Bedroom
 solid(-4.78,.26,0,1.88,.52,1.34,dark);b(-4.78,.55,0,1.88,.21,1.39,0xf6ebd4)
 b(-5.69,.74,0,.11,1.26,1.45,wood)
 w.prop('blanket',-4.49,.65,0,.91,PI/2,g);w.prop('pillow',-5.35,.66,0,1.16,PI/2,g,{cloth:0xeaebd7})
 solid(-3.96,.38,-1.54,.94,.76,.66,wood)
 for(let i=0;i<2;i++){b(-3.96,.23+i*.33,-1.19,.83,.28,.035,dark);b(-3.96,.23+i*.33,-1.14,.18,.04,.05,brass)}
 w.prop('lamp',-4.17,.77,-1.65,1.43,0,g,{cloth:w.lit(burning?0x98412c:0xffdda4),ivory:w.lit(0xffffcf)})
 w.light(-4.04,1.28,-1.37,0xffac60,burning?1.75:2.55,4.45);w.glow(-4.13,1.22,-1.48,1.65,0xffb464,.59,g)
 b(-3.79,.898,-1.36,.47,.24,.17,iron);b(-3.72,1.033,-1.35,.15,.04,.09,brass)
 const clock=w.pic(-3.79,.90,-1.271,.418,.164,label(burning?'8:88':'02:17','#101322','#ff975b',141),g)
 windowPane(w,g,-3.34,-1.92,1.54);b(-3.9,.006,.51,2.23,.012,2.03,w.mat(0xf5f0db,'rug'))
 solid(-5.39,.35,1.47,.68,.7,.62,wood);solid(-5.39,.35,-1.47,.68,.7,.62,wood)
 for(let k=0;k<7;k++)b(-4.75+k*.13,.36,1.56,.11,.64+rand()*.4,.43,k%2?iron:0x996947)
 function picture(x,y,z,k,a=0){
  let fr=w.group(x,y,z);fr.rotation.y=a;w.box(0,0,0,.99,.78,.06,dark,fr);w.box(0,0,.04,.92,.72,.026,trim,fr);w.pic(0,0,.057,.84,.64,fjord(k),fr);return fr
 }
 picture(-3.47,1.65,1.699,5,PI)
 shift(bedroom,-.78,0,1,.91)
 const living=mark()
 // Living room
 const frames=[picture(-1.85,1.65,-1.46,1,PI/2),picture(-1.86,1.63,1.46,2,PI/2),picture(-.7,1.78,2.47,3,PI)]
 solid(-.25,.325,-1.99,2.26,.65,.64,wood)
 for(let j=0;j<3;j++){b(-.96+j*.71,.34,-1.645,.68,.53,.062,dark);b(-.96+j*.71,.39,-1.6,.17,.04,.04,brass)}
 // Stationary walnut CRT with inset tube, ventilation, controls and a braided lead.
 const tv=w.group(-.40,.65,1.99);tv.rotation.y=PI
 tv.name='CRT'
 const brushed=w.mat(0xd0dae0,'steel',1,46)
 for(const x of [-.53,.53])w.box(x,.045,0,.14,.09,.4,iron,tv)
 w.box(0,.54,0,1.57,.93,.55,dark,tv)
 w.box(0,.54,.28,1.49,.85,.06,brushed,tv)
 w.box(-.14,.54,.315,1.10,.77,.045,iron,tv)
 const screen=w.pic(-.14,.54,.342,1.02,.69,paint(384,256,(c,a,h)=>{
   const grad=c.createRadialGradient(190,128,10,190,128,210)
   grad.addColorStop(0,'#66999f');grad.addColorStop(1,'#122b35')
   c.fillStyle=grad;c.fillRect(0,0,a,h)
   for(let y=0;y<h;y+=3){c.fillStyle='#0827336b';c.fillRect(0,y,a,1)}
   c.fillStyle='#ccfff1';c.font='bold 24px monospace';c.fillText('02:17',22,42)
   for(let i=0;i<a;i+=2){let d=rand()*50*(.18+.8*Math.pow(cos(i*.04),8));c.fillRect(i,140-d,1,2*d)}
 }),tv)
 for(const y of [.6,.82]){
   w.cyl(.57,y,.35,.087,.09,iron,tv).rotation.x=PI/2
   w.box(.57,y,.4,.017,.085,.012,trim,tv).rotation.z=.47
 }
 for(let i=0;i<8;i++)w.box(.57,.21+i*.032,.318,.24,.014,.02,iron,tv)
 w.line([[-.97,.75,2.22],[-1.4,.48,2.2],[-1.56,.11,2.16],[-1.72,.25,2.18]],.016,iron,g)
 w.batch(tv)
 const note=w.pic(.21,.664,-1.936,.51,.35,paint(512,352,(c,a,h)=>{
   c.fillStyle='#dfc79c';c.fillRect(0,0,a,h)
   c.strokeStyle='#4c3936';c.lineWidth=1.7
   for(let j=0;j<8;j++){
    c.beginPath();c.moveTo(40,63+31*j)
    for(let i=0;i<53;i++)c.lineTo(43+7*i,59+j*31+rand()*14)
    c.stroke()
   }
   c.strokeStyle='#9e56299b';c.lineWidth=5;c.beginPath();c.arc(435,67,62,0,PI*2);c.stroke()
 }))
 note.rotation.set(-PI/2,0,.12)
 w.prop('cup',-.37,.663,-1.91,1.32,0,g);w.prop('cup',-.86,.663,-1.94,1.26,.29,g)
 solid(-.41,.31,2.018,1.84,.62,.58,wood);b(-.4,.64,2,1.9,.04,.62,dark)
 b(-.41,.28,1.52,1.1,.04,.36,wood)
 for(let x of [-.84,.02])b(x,.14,1.52,.054,.28,.29,dark)
 for(let i=0;i<15;i++)b(-.43+.79*(rand()-.5),.317,1.52+.24*(rand()-.5),.068,.014,.041,0x86bfb2).rotation.y=i*7
 w.cyl(-.21,.347,1.59,.049,.146,0x53968b,g).rotation.z=PI/2
 const blue=w.light(-.23,1.48,1.48,0x75ccff,2.1,3.2)
 windowPane(w,g,2.07,-2.32,1.72)
 for(let i=0;i<11;i++)b(1.32+i*.148,.41,-2.17,.109,.59,.18,0xb8b3a6)
 b(1.22,.371,.49,1.19,.057,.68,wood);for(let dx of [-.49,.49])b(1.22+dx,.17,.49,.08,.34,.58,dark);w.obstacle(1.22,.49,1.19,.68)
 b(-.4,.006,.67,2.8,.012,1.59,w.mat(0xc8d4d9,'rug'))
 // Floor-mounted enamel refrigerator, raised gasket, handles and kick grille.
 const fridge=w.group(3.59,0,-1.75)
 fridge.name='Cold cabinet'
 const shell=w.mat(0xbad2c8,'steel',1,32)
 w.box(0,.09,0,.91,.18,.87,iron,fridge)
 w.box(0,1.05,0,1.02,1.93,.92,brushed,fridge)
 for(let i=0;i<11;i++)w.box(-.36+i*.073,.064,.45,.036,.082,.04,metal,fridge)
 w.obstacle(3.59,-1.7,1.02,1.11)
 w.shadow(3.59,-1.43,2,1.85)
 w.batch(fridge)
 const hinge=w.group(.5,0,.49,fridge),lid=w.group(-.5,0,-.49,hinge)
 for(const [y,h] of [[.74,1.19],[1.68,.64]]){
   w.box(0,y,.48,.99,h,.065,iron,lid)
   w.box(0,y,.55,.965,h-.036,.108,shell,lid)
   w.box(-.35,y,.657,.053,h*.52,.066,brass,lid)
   for(let sign of [-1,1])w.box(-.35,y+sign*h*.24,.63,.065,.039,.09,brass,lid)
 }
 w.pic(.1,1.7,.608,.37,.135,label('POLAR','#2a4b50','#ffdb97',101),lid)
 w.box(.12,1.09,.612,.27,.31,.012,trim,lid).rotation.z=.15
 w.ball(.16,1.21,.63,.034,.034,.02,0xe0593c,lid)
 w.batch(lid)
 solid(3.55,.45,-.47,.71,.9,1.08,wood);b(3.54,.92,-.47,.76,.06,1.13,trim)
 w.prop('kettle',3.55,.96,-.64,1,.6,g);w.prop('cup',3.45,.96,-.19,1.3,0,g)
 const knife=w.group(3.26,.98,-.5)
 w.box(0,0,0,.055,.017,.32,w.lit(0xf0ffff),knife);w.box(0,0,.23,.05,.047,.17,iron,knife)
 const glint=w.glow(0,.04,-.093,.65,0xcbffff,.68,knife)
 const pup=w.seal(2.64,0,-.64,1.15,-.68),ps=w.shadow(2.64,-.64,1.8,1.69)
 shift(living,.9,0)
 const held=w.group();const lap=w.seal(0,0,0,.49,-.75,held)
 const portal=w.group(6,.589,4.78);portal.rotation.x=-PI/2;portal.scale.set(.54,.8,.08)
 const spiral=[]
 for(let arm=0;arm<6;arm++)for(let j=0;j<62;j++){
   for(const v of [0,2,3,0,3,1]){
    const t=(j+(v>>1))/62,a=t*6.84+arm*PI/3
    const radius=.028+.61*t+(v&1)*.052*sin(t*PI)
    spiral.push(radius*cos(a),radius*sin(a),-.12*(1-t))
   }
 }
 const swirl=new T.BufferGeometry()
 swirl.setAttribute('position',new T.Float32BufferAttribute(spiral,3))
 w.mesh(swirl,new T.MeshBasicMaterial({color:0x8deef9,side:T.DoubleSide,transparent:true,opacity:.89}),0,0,0,portal)
 w.glow(0,0,-.35,3.55,0x38f5ee,.94,portal)
 // Bathroom with a low, rounded enamel tub and animated water.
 const bathroom=mark()
 const cx=6.56,cz=.72
 function contour(a,d,r){
   const shape=new T.Shape()
   shape.moveTo(-a+r,-d);shape.lineTo(a-r,-d);shape.quadraticCurveTo(a,-d,a,-d+r);shape.lineTo(a,d-r);shape.quadraticCurveTo(a,d,a-r,d);shape.lineTo(-a+r,d);shape.quadraticCurveTo(-a,d,-a,d-r);shape.lineTo(-a,-d+r);shape.quadraticCurveTo(-a,-d,-a+r,-d);return shape
 }
 const tub=contour(.51,1.54,.22);tub.holes=[contour(.415,1.44,.17)]
 const tubMesh=w.mesh(new T.ExtrudeGeometry(tub,{depth:.59,bevelSegments:3,bevelSize:.026,bevelThickness:.032}),w.mat(0xf8f8ef,'tile',1,54),cx,.05,cz,g);tubMesh.rotation.x=-PI/2
 w.obstacle(cx,cz,1.03,3.08);b(cx,.087,cz,.83,.14,2.88,0xc9e0e3)
 const water=w.mesh(new T.ShapeGeometry(contour(.42,1.44,.17)),new T.MeshPhongMaterial({color:0x4caabe,transparent:true,opacity:.83,shininess:85,specular:0xddffff}),cx,.2,cz)
 water.rotation.x=-PI/2
 const rings=[]
 for(let i=0;i<4;i++){let r=w.mesh(new T.RingGeometry(.965,1,40),new T.MeshBasicMaterial({color:0xcbffff,transparent:true,side:T.DoubleSide}),cx,.2,cz-.97);r.rotation.x=-PI/2;rings.push(r)}
 w.line([[6.57,.64,-.82],[6.57,.94,-.82],[6.57,.98,-.41],[6.57,.88,-.41]],.033,metal,g)
 const stream=w.cyl(6.57,.6,-.41,.026,1,0xabe8f0)
 for(let i=0;i<2;i++){w.cyl(6.41+i*.32,.73,-.64,.057,.14,metal,g);w.cyl(6.41+i*.32,.812,-.64,.055,.035,i?0xb6412a:0x68acd6,g)}
 w.prop('sink',5.39,0,-.57,.96,0,g);w.obstacle(5.39,-.57,.77,.69)
 b(5.39,1.57,-.988,1.04,1.16,.08,wood)
 const mirror=w.pic(5.39,1.57,-.941,.97,1.04,paint(300,300,(c,a,h)=>{const gr=c.createLinearGradient(0,0,300,260);gr.addColorStop(0,'#487382');gr.addColorStop(.45,'#b6dce4');gr.addColorStop(1,'#4b7287');c.fillStyle=gr;c.fillRect(0,0,a,h);for(let j=0;j<55;j++){c.fillStyle='#ffffff36';c.fillRect(rand()*300,rand()*300,rand()*3,rand()*48)}}),g,0)
 b(5.69,.012,1.14,1.1,.021,.68,w.mat(0x7e9aae,'fabric'))
 shift(bathroom,.03,4.32,.91,.64)
 // Both meshes were rotated around X. Their local Y now spans the length of the bath.
 tubMesh.scale.set(.91,.64,1)
 water.scale.set(.91,.64,1)
 if(!burning&&!ruins)reflections(w,mirror,water)
 if(burning||ruins)collapse(w,tv,fridge,hinge,ruins)
 if(ruins){
  screen.visible=false
  frames.forEach((m,i)=>{m.position.y=.065;m.rotation.x=-1.55;m.rotation.z=.44*i;m.position.z*=.83})
  w.box(2.08,1.332,-2.09,.75,.06,.44,dark,g)
 }
 livedIn(w,g,burning||ruins,wood,dark,metal,brass)
 dress(w,g,burning||ruins,wood,dark,metal,brass)
 w.batch(g)
 if(burning)inferno(w,{frames,blue,screen})
 let fill=0
 w.perFrame.push((t,dt,cam,state)=>{
   const id=state.id
   ambient.intensity=(burning?1.12:.87)*state.bright
   door.rotation.y+=((state.open?1.56:0)-door.rotation.y)*clamp(dt*7)
   note.visible=['clock','door','letter','morningAlarm','morningLetter'].includes(id)
   portal.visible=id==='portal';portal.children.forEach((r,i)=>r.rotation.z+=dt*(i%2?1:-1)*1.62)
   const bath=['valve','mist','pet','tag'].includes(id)
   water.visible=bath||['chain','portal'].includes(id)
   if(id==='mist')fill=clamp(state.age/6.5)
   else fill=water.visible&&id!=='valve'?1:0
   water.position.y=.19+.37*fill+.005*sin(t*4)
   stream.visible=id==='mist'&&fill<1;stream.scale.y=.91-water.position.y;stream.position.y=.9-stream.scale.y*.5
   rings.forEach((r,i)=>{r.visible=water.visible&&fill>0;let k=(t*(stream.visible?.9:.36)+i/4)%1;r.position.y=water.position.y+.007;r.scale.setScalar(.262*k);r.material.opacity=(1-k)*.8})
   pup.visible=bath||id==='pup';ps.visible=id==='pup'
   if(bath){pup.position.set(6,water.position.y-.06,cz*.64+4.32);pup.rotation.y=.45+.14*sin(t*1.9)}
   held.visible=['bath','chain','portal'].includes(id)
   if(held.visible){held.quaternion.copy(cam.quaternion);held.position.copy(v(.23,-.40,-.64).applyQuaternion(cam.quaternion).add(cam.position));lap.position.y=sin(t*3)*.009}
   if(ruins)blue.intensity=0;else if(!burning)blue.intensity=1.7+.15*sin(18*t)
   glint.material.opacity=.16+.68*Math.pow(Math.max(0,sin(4*t)),8)
   let flying=id==='letter'&&state.fx&&state.jolt>0
   knife.position.x=flying?4.16-3.8*sin(PI*state.jolt/.32):4.16;knife.position.y=flying?1.32:.98;knife.rotation.z=flying?state.jolt*29:0
 })
}

