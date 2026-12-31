import {margin} from './leads.js'
import {swim,blizzard} from './storm.js'
import {fjord,widthAt} from './fjord.js'
import * as T from 'three'
import {v,rand,PI,sin,cos,clamp,label,paint} from './stage.js'
const iceBlue=0xb9e2ec,coral=0xf37945,iron=0x253945
export function outSky(w,night=false){
 const s=w.scene
 s.background=new T.Color(0x6290ab);s.fog=new T.FogExp2(night?0x142641:0x7aa2bb,night?.023:.0145)
 s.add(new T.HemisphereLight(0xeafaff,0x7392ad,night?1.2:2.05))
 let sun=new T.DirectionalLight(0xffe4c6,night?1.4:2.5);sun.position.set(4,6,3);s.add(sun)
 const sky=w.mesh(new T.SphereGeometry(170,48,36),new T.ShaderMaterial({
 side:T.BackSide,depthWrite:false,uniforms:{u:{value:0},night:{value:night?1:0}},
 vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 d; uniform float u,night;
 void main(){
 vec3 n=normalize(d);float h=max(0.,n.y),a=n.x*2.+n.z*1.52;
 vec3 col=mix(vec3(.018,.105,.215),mix(vec3(.40,.65,.74),vec3(.13,.24,.36),night),exp(-h*5.));
 col+=vec3(.42,.22,.12)*exp(-abs(h-.04)*18.)*(1.-night)*(.4+.6*abs(n.z));
 float p=a+.09*sin(a*4.+u*.12)+.017*sin(14.*a+u*.09)+.028*sin(6.*a);
 float f=h-.23-.115*sin(2.3*p+u*.05)-.12*p;
 float g=exp(-abs(f)*7.)*smoothstep(-.04,.023,f)*(.67+.2*sin(p*49.)+.13*sin(p*97.));
 col+=mix(vec3(.09,.72,.53),vec3(.49,.23,.62),smoothstep(0.,.28,f))*g*(1.-night*.68);
 col+=vec3(.02,.18,.22)*exp(-abs(f+.02)*18.);
 gl_FragColor=vec4(col,1.);}`
 }),0,0,0)
 sky.renderOrder=-10
 const stars=[]
 for(let i=0;i<2300;i++){
  const a=rand()*PI*2,h=rand()*1.41+.09,r=108
  stars.push(cos(h)*r*sin(a),r*sin(h),r*cos(h)*cos(a))
 }
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(stars,3))
 const dots=new T.Points(geo,new T.PointsMaterial({size:1.5,sizeAttenuation:false,color:0xfffced,fog:false,transparent:true,opacity:.82}));s.add(dots)
 const moon=new T.MeshBasicMaterial({color:0xfff2d2,fog:false})
 w.ball(26,19,-74,3.6,3.6,3.6,moon);const haze=w.glow(26,19,-73,35,0xffe4af,.52);haze.material.fog=false
 const bg=w.group()
 for(let i=0;i<85;i++){
   const a=i*.46,r=39+rand()*30,h=rand()*12+3
   const mountain=w.mesh(new T.ConeGeometry(7+rand()*10,h,6),w.mat(i%3?0x4a7088:0x55758c),sin(a)*r,h*.5-2,cos(a)*r,bg)
   mountain.rotation.y=rand()*6;mountain.rotation.z=rand()*.4-.2
   const cap=mountain.clone();cap.material=w.mat(iceBlue);cap.scale.set(.5,.46,.5);cap.translateY(.27*h);bg.add(cap)
 }
 w.batch(bg)
 w.perFrame.push((t,dt,cam)=>{sky.position.copy(cam.position);sky.material.uniforms.u.value=t;dots.position.copy(cam.position);dots.material.opacity=.75+.12*sin(t)})
}
function snow(w,count=420){
 let g=new T.BufferGeometry(),xyz=[]
 for(let i=0;i<count;i++)xyz.push(rand()*22-11,rand()*10,rand()*22-11)
 const a=new T.Float32BufferAttribute(xyz,3);g.setAttribute('position',a)
 const snow=new T.Points(g,new T.PointsMaterial({size:.044,transparent:true,opacity:.68,map:w.halo,depthWrite:false}));w.scene.add(snow)
 w.perFrame.push((t,dt,cam,state)=>{snow.visible=state.fx;if(!snow.visible)return
   snow.position.set(cam.position.x,0,cam.position.z)
   for(let i=0;i<a.array.length;i+=3){a.array[i]+=dt*(.28+sin(i)*.3);a.array[i+1]-=dt*(.44+.25*sin(i));if(a.array[i+1]<-.1)a.array[i+1]=9.9;if(a.array[i]>11)a.array[i]-=22}
   a.needsUpdate=true
 })
}
export function title(w){
 outSky(w);snow(w,180*w.level)
 let mat=w.mat(0xd4eaff,'sea',14,46)
 w.box(0,-.37,0,155,.4,155,mat)
 const floe=w.mesh(new T.CylinderGeometry(2.02,2.38,.58,12),w.mat(0xf1ffff,'ice',2,39),.85,-.29,0)
 floe.scale.z=.76
 const g=w.group()
 for(let i=0;i<110;i++){
  const x=rand()*60-30,z=rand()*-29-3
  const b=w.mesh(new T.CylinderGeometry(.8,1,.4,6),w.mat(i%3?iceBlue:0x6993aa),x,rand()*.16-.24,z,g)
  b.scale.set(rand()*4+.5,rand()*.86+.3,rand()*2+.3)
 }
 w.batch(g)
 const pup=w.seal(.96,.01,.08,2.05,-.8);w.shadow(1,0,2.7,1.84)
 w.light(1,2,1.8,0xffeacf,4,6)
 w.perFrame.push((t,dt,cam)=>{pup.rotation.y=-.78+.075*sin(t*.83);mat.map.offset.x=t*.004;cam.position.set(.1,.9+.025*sin(t*.5),3.5);cam.lookAt(cam.aspect<1?.8:.05,.74,-.2);cam.fov=cam.aspect<1?62:40;cam.updateProjectionMatrix()})
}
function tower(w,x,z,scale,base){
 const g=w.group(x,0,z,base);g.scale.setScalar(scale)
 for(let k=0;k<5;k++)w.mesh(new T.CylinderGeometry(.72-k*.072,.792-k*.072,.85,14),k%2?0xab3827:0xf3eee0,0,.425+k*.85,0,g)
 w.cyl(0,4.28,0,.75,.14,iron,g);w.cyl(0,4.65,0,.43,.65,w.lit(0xffd694),g);w.mesh(new T.ConeGeometry(.78,.5,12),iron,0,5.15,0,g)
 for(let k=0;k<8;k++)w.cyl(.48*sin(k*PI/4),4.65,.48*cos(k*PI/4),.03,.74,iron,g)
 w.glow(0,4.7,0,4,0xffcc69,.81,g)
}
export function ice(w){
 blizzard(w)
 const g=w.group(),metal=w.mat(0x97b9c8,'',1,55)
 fjord(w,g)
 for(const [x,z] of [[-12,-24],[12,-17]])w.cyl(x,-.42,z,1.98,.91,w.mat(0xb2c8db,"ice"),g)
 for(let i=0;i<3;i++){
   w.cyl(-.5+i*.5,.55,2.06,.056,1.1,metal,g)
   w.box(-.5+i*.5,1.11,2.06,.14,.09,.14,w.lit(0x9cf6ed),g)
   w.glow(-.5+i*.5,1.12,2.06,.7,0x76e3ee,.61,g)
 }
 // Narrow splinters and blue pressure ridges flanking the seal trail.
 for(const side of [-1,1]){
   tower(w,side*12,side<0?-24:-17,side<0?1.6:1.04,g)
   for(let i=0;i<17;i++){
     const z=3-i*1.25,x=side*(widthAt(z)-.46-rand()*.32)
     if(margin(x,z)<.2)continue
     const h=.12+rand()*.57
     for(let j=0;j<3;j++){
       const shard=w.mesh(w.geom.spot,j===0?0x418da2:j===1?0x85c8dc:0xc5f6fe,x+j*.14,.09,z+j*.17,g)
       shard.scale.set(.19+rand()*.2,h*(1+j*.23),.25+rand()*.34)
       shard.rotation.z=side*(.1+j*.23)
     }
   }
 }
 const crack=w.group()
 for(const points of [[[-5,.02,2],[-2,.02,2.25],[-1,.02,1.85],[.2,.02,2.3],[1.35,.02,2.12]],[[-1,.022,1.85],[-.88,.022,1.37],[-1.12,.022,1.25]]])w.line(points,.046,0x17334a,crack)
 const pod=[]
 for(let i=0;i<6;i++){
   const a=PI*i/3
   pod.push(w.seal(2.51*sin(a),-.64,-15.55+2.51*cos(a),i===2?1.65:1.36,PI+a,w.root,true))
 }
 w.light(0,.92,-15.55,0x64ffef,5,6)
 const pup=w.seal(4.72,-.61,4.65,1.2)
 w.pup=pup
 function floatAt(animal,x,z,t){
    animal.position.set(x,-.46+.08*sin(x*.91+z*.48+t*1.91)+.045*sin(z*1.22-t*1.6)-.148*animal.scale.y+.016*sin(t*3+x),z)
    animal.rotation.x=.056*sin(t*2.15+x)
 }
 w.batch(g)
 let f=0,first=true
 w.perFrame.push((t,dt,cam,state)=>{
   pod.forEach((seal,i)=>{
     const a=PI*i/3+.23*sin(t*.51),r=2.39+.14*sin(t*1.32+i)
     floatAt(seal,r*sin(a),-15.55+r*cos(a),t)
     seal.rotation.y=PI+a
   })
   if(state.fall){swim(pup,state.fall);return}
   const z=state.id==='land'?4.65:state.id==='circle'?Math.max(-15.55,cam.position.z-4.6):2.43
   if(first){f=z;first=false}
   f+=Math.max(-1,Math.min(1,(z-f)*.7))*dt*2.2
   const blend=clamp((-f-12.6)/2.84)
   const x=(widthAt(f)+1.14+.12*sin(t))*(1-blend)
   floatAt(pup,x,f,t)
   const yaw=Math.abs(f-z)>.34?PI:Math.atan2(cam.position.x-x,cam.position.z-f)
   pup.rotation.y+=Math.atan2(sin(yaw-pup.rotation.y),cos(yaw-pup.rotation.y))*clamp(dt*6)
   crack.visible=state.id!=='land'
 })
}
