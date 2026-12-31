import * as T from 'three'
import {rand,PI,sin,cos,clamp,v,paint} from './stage.js'
export function automatic(renderer){
 const gl=renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
 if(info&&/swiftshader|llvmpipe|microsoft basic render/i.test(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)))return 1
 const cores=navigator.hardwareConcurrency||4,ram=navigator.deviceMemory||4
 if(cores<4||ram<4)return 1
 if(cores>=8&&ram>=6)return 3
 return 2
}
export function configure(w,quality,area,renderer){
 w.level=quality
 const shadow=quality===3&&(['home','ice','fire','archive','ruins'].includes(area))
 renderer.shadowMap.enabled=shadow;renderer.shadowMap.type=T.PCFSoftShadowMap
 if(shadow){
  let light
  if(area!=='ice'){
    light=new T.SpotLight(area!=='fire'?0xffddab:0xff8d47,area==='home'?4.4:5.7,9,1.36,.8,1.6)
    light.position.set(.74,2.67,.1);w.scene.add(light);light.target.position.set(.5,.05,-.45);w.scene.add(light.target)
    light.shadow.camera.near=.16;light.shadow.camera.far=9
  }else{
    light=w.scene.children.find(x=>x.isDirectionalLight)
    const d=area==='menu'?3:14
    light.position.set(7,12,-6)
    light.target.position.z=area==='menu'?0:-6;w.scene.add(light.target)
    Object.assign(light.shadow.camera,{left:-d,right:d,top:d,bottom:-d,near:.2,far:46});light.shadow.camera.updateProjectionMatrix()
  }
  light.castShadow=true
  const size=1024;light.shadow.mapSize.set(size,size)
  light.shadow.bias=-.00045;light.shadow.normalBias=.021;light.shadow.autoUpdate=false;light.shadow.needsUpdate=true
  w.shadowLight=light
  w.scene.traverse(o=>{
   if(!o.isMesh||!(o.material.isMeshStandardMaterial||o.material.isMeshPhongMaterial||o.material.isMeshLambertMaterial)||o.material.transparent)return
   o.castShadow=true;o.receiveShadow=true
  })
  let shadowTime=0
  w.perFrame.push((t,dt)=>{shadowTime-=dt;if(shadowTime<=0){light.shadow.needsUpdate=true;shadowTime=area==="ice"?.18:Infinity}})
 }
 if(['home','fire','ruins','archive'].includes(area))interior(w,quality,area==='fire')
 if(area==='ice'||area==='menu')chips(w,area,quality)
}
function interior(w,q,burning){
 const count=[0,240,547,916][q]
 const xyz=new Float32Array(count*3),geo=new T.BufferGeometry()
 for(let k=0;k<count;k++){
  const [x,z,dx,dz]=[[-6.45,-1.6,3.3,3.2],[-1,-2.3,6,4.55],[2,2.5,2,4.4],[4.35,3.71,2.1,2.1],[-1,-2.3,6,4.55],[-.45,3.8,1.96,1.9],[-6.45,-1.6,3.3,3.2]][k%7]
  xyz[k*3]=x+rand()*dx;xyz[k*3+1]=rand()*2.47;xyz[k*3+2]=z+rand()*dz
 }
 const pos=new T.BufferAttribute(xyz,3);geo.setAttribute('position',pos)
 const dust=new T.Points(geo,new T.PointsMaterial({map:w.halo,color:burning?0xcac6bc:0xffe8b7,size:burning?.094:.067,depthWrite:false,transparent:true,opacity:burning?.78:.79}))
 w.scene.add(dust)
 w.perFrame.push((t,dt,c,s)=>{
  dust.visible=s.fx
  if(!s.fx)return
  for(let i=0;i<xyz.length;i+=3){xyz[i]+=sin(t*.72+i)*dt*.086;xyz[i+1]=(xyz[i+1]+dt*(burning?.21:.034))%2.64}
  pos.needsUpdate=true
 })
 if(q>1&&!burning){
  const texture=paint(256,256,c=>{
   for(let i=0;i<256;i++){
    const a=c.createLinearGradient(0,0,0,256),f=Math.pow(sin(i/255*PI),1.45)*(.14+.045*sin(i*.22)+.022*rand())
    a.addColorStop(0,'rgba(177,224,255,'+f+')');a.addColorStop(1,'rgba(177,224,255,0)')
    c.fillStyle=a;c.fillRect(i,0,1,256)
   }
  })
  const mat=new T.MeshBasicMaterial({map:texture,side:T.DoubleSide,transparent:true,depthWrite:false,blending:T.AdditiveBlending})
  for(const [x,z] of [[-3.45,-1.68],[2,-2.03]]){
   const sheet=w.mesh(w.geom.plane,mat,x-.12,1.15,z+.98)
   sheet.scale.set(2.1,2.9,1);sheet.rotation.x=-.83;sheet.rotation.z=.18
  }
  w.perFrame.push((t,dt,cam,s)=>mat.opacity=s.fx?.8:0)
 }
 const splash=new Float32Array(3*[0,9,19,32][q])
 let geo2=new T.BufferGeometry(),dots=new T.BufferAttribute(splash,3)
 geo2.setAttribute('position',dots)
 const drops=new T.Points(geo2,new T.PointsMaterial({color:0xc9faff,size:.022,transparent:true,opacity:.78}))
 drops.frustumCulled=false;w.scene.add(drops)
 w.perFrame.push((t,dt,cam,s)=>{
   drops.visible=s.id==='mist'&&s.age<6.5&&s.fx
   if(!drops.visible)return
   for(let i=0;i<splash.length;i+=3){
     const u=(t*2.65+i*.1254)%1,d=u*.15
     dots.setXYZ(i/3,5.66+cos(i)*d,.2+.37*s.age/6.5+.108*4*u*(1-u),4.19+sin(i)*d)
   }
   dots.needsUpdate=true
 })
}
import {margin} from './leads.js'
function chips(w,area,q){
 const g=w.group(),main=area==='menu'
 for(let i=0;i<(main?12:q*27);i++){
   const x=main?rand()*3-.68:rand()*4.6-2.3,z=main?-.63+rand()*.52:rand()*19-13
   if(!main&&(margin(x,z)<.22||z< -5&&z> -8.5))continue
  let m=w.mesh(new T.OctahedronGeometry(.04+rand()*.076),i%2?0xe0ffff:0x85afc6,x,.029,z,g)
   m.scale.set(1.25,.35+rand()*.71,.76);m.rotation.y=rand()*6
 }
 w.batch(g)
 if(main)return
 const data=new Float32Array(q*18*3),geo=new T.BufferGeometry(),a=new T.BufferAttribute(data,3)
 geo.setAttribute('position',a)
 const shards=new T.Points(geo,new T.PointsMaterial({size:.054,color:0xe0ffff}));shards.frustumCulled=false;w.scene.add(shards)
 w.perFrame.push((t,dt,cam,s)=>{
  const u=s.age/1.32
  shards.visible=s.fx&&s.id==='trail'&&u<1
  if(shards.visible){
   for(let i=0;i<a.count;i++)a.setXYZ(i,-2.93+(i*13.27%4.34),.015+Math.max(0,4*u*(1-u)*(.31+.25*cos(i))),2.13+sin(i)*u*.7)
   a.needsUpdate=true
  }
 })
}
