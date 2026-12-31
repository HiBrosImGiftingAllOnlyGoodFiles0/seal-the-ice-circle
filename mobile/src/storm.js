import * as T from 'three'
import {clamp,sin,cos,PI,v} from './stage.js'
import {margin} from './leads.js'
export {margin}
const ease=x=>{x=clamp(x);return x*x*(3-2*x)}
export function loseFooting(w,pc,cam){
 const gap=margin(pc.x,pc.z)
 const n=[v(1,0,0),v(-1,0,0),v(0,0,1),v(0,0,-1)].sort((a,b)=>margin(pc.x+a.x*.13,pc.z+a.z*.13)-margin(pc.x+b.x*.13,pc.z+b.z*.13))[0]
 const bank=v(pc.x,0,pc.z).addScaledVector(n,gap)
 return {n,bank,from:cam.position.clone(),rotation:cam.quaternion.clone(),pup:w.pup.position.clone(),t:0}
}
export function dive(camera,fall,dt,fx,sound){
 const {n,bank,from,rotation}=fall
 const before=fall.t,t=fall.t+=dt
 for(const cue of [.74,3.48])if(before<cue&&t>=cue)sound('water',.68,.82,0,1.48)
 const f=ease(t/.92),depth=ease((t-2.45)/3.37)
 camera.position.copy(bank).addScaledVector(n,2.34+depth*.92)
 camera.position.y=-.28-depth*2.41+.049*sin(t*6)
 camera.position.lerp(from,1-f)
 camera.lookAt(bank.x,camera.position.y+.56+depth*.36,bank.z)
 camera.quaternion.slerp(rotation,1-f)
 if(fx)camera.rotateZ(.082*sin(t*3)*(1-depth))
 camera.fov=fall.fov+(66-fall.fov)*f
 camera.updateProjectionMatrix();camera.updateMatrixWorld()
 const veil=document.getElementById('submerged')
 veil.style.opacity=String(.24*depth+.76*ease((t-5.17)/.85))
}
export function swim(pup,fall){
 const {t,n,bank}=fall
 const run=ease(t/1.9),swim=ease((t-3.04)/2.82)
 pup.position.copy(bank).addScaledVector(n,.42).lerp(fall.pup,1-run)
 pup.position.addScaledVector(n,1.83*swim)
 pup.position.y=-.64+.063*Math.abs(sin(t*11))*(1-run)+.12*sin(swim*6.28)-2.34*swim+.03*sin(t*6)
 pup.rotation.order='YXZ'
 pup.rotation.set(.22*ease((t-1.57)/.5)+.43*sin(swim*PI)-.41*swim,Math.atan2(n.x,n.z),.114*sin(t*4))
}
export function blizzard(w){
 const count=[0,740,1420,2440][w.level]
 const geometry=new T.BufferGeometry(),xyz=new Float32Array(count*6)
 const coord=new T.BufferAttribute(xyz,3);geometry.setAttribute('position',coord)
 const lines=new T.LineSegments(geometry,new T.LineBasicMaterial({color:0xe5faff,opacity:.53,transparent:true,depthWrite:false}))
 lines.frustumCulled=false;w.scene.add(lines)
 const bubbles=new T.Points(geometry,new T.PointsMaterial({map:w.halo,size:.08,opacity:.67,transparent:true,depthWrite:false,color:0xaeefff}))
 bubbles.frustumCulled=false;w.scene.add(bubbles)
 const speed=Array.from({length:count},(_,i)=>[i*13.3827%20,i*.6229%8,i*37.862%18,3.4+1.18*sin(i*31)])
 w.perFrame.push((t,dt,cam,s)=>{
  const under=cam.position.y<-.54
  lines.visible=s.fx&&!under;bubbles.visible=s.fx&&under
  if(!s.fx)return
  lines.position.copy(cam.position);bubbles.position.copy(cam.position)
  const wind=2.15*sin(t*.76)
  for(let i=0;i<count;i++){
   const [u,v,z0,r]=speed[i]
   let x=(u+t*r+wind)%20-10,y=4-(v+t*(1.15+r*.19))%8,z=z0-9
   if(under){x=(u-10)*.4+.1*sin(t+i);y=(v+t*1.3)%8-4;z*=.45}
   coord.setXYZ(2*i,x,y,z);coord.setXYZ(2*i+1,x+(under?.005:r*.035),y-(under?.01:.049),z+.02)
  }
  coord.needsUpdate=true
 })
}
