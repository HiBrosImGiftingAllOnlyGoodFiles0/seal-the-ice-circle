import {Reflector} from 'three/examples/jsm/objects/Reflector.js'
import * as T from 'three'
import {clamp,PI,sin,cos} from './stage.js'

export function reflections(w,mirror,water){
 if(w.level<2)return
 const panels=[]
 let rendering=false
 function add(src,waterPlane,size,floor=false){
  const surface=new Reflector(src.geometry,{textureWidth:size,textureHeight:size,clipBias:.003,color:waterPlane?0x678d92:0x8c9fa7,multisample:0})
  surface.getRenderTarget().texture.type=T.UnsignedByteType
  surface.position.copy(src.position);surface.rotation.copy(src.rotation);surface.scale.copy(src.scale)
  if(waterPlane){
   surface.material.transparent=true;surface.material.opacity=.45
   surface.material.fragmentShader=surface.material.fragmentShader.replace('void main()', 'void main()').replace(/gl_FragColor\s*=\s*vec4\((.*),\s*1\.0\s*\);/,floor?'gl_FragColor = vec4($1, 0.206);':'gl_FragColor = vec4($1, 0.54);')
   surface.material.depthWrite=false;surface.renderOrder=2
  }else surface.position.z+=.006
  const reflect=surface.onBeforeRender
  surface.onBeforeRender=function(renderer,scene,cam){
   if(rendering)return
   rendering=true
   const old=panels.map(p=>p.visible)
   panels.forEach(p=>p.visible=false)
   try{reflect.call(this,renderer,scene,cam)}
   finally{panels.forEach((p,i)=>p.visible=old[i]);rendering=false}
  }
  panels.push(surface);w.root.add(surface)
  w.perFrame.push((t,dt,cam)=>{
   surface.visible=floor?cam.position.x> -2.6&&cam.position.z<3.05:cam.position.x>3.6&&cam.position.z>3.1&&(!waterPlane||src.visible)
   if(waterPlane)surface.position.y=src.position.y+.002
  })
 }
 add(mirror,false,w.level===3?512:256)
 add(water,true,w.level===3?320:160)
 if(w.level===3){
  const floor=new T.Object3D()
  floor.geometry=w.geom.plane;floor.position.set(2.1,.001,0);floor.rotation.x=-PI/2;floor.scale.set(6.53,4.73,1)
  add(floor,true,320,true)
 }
 w.mirror={dispose(){for(const p of panels)p.dispose()}}
}

export function collapse(w,tv,fridge,lid,ruins){
 const loose=[],mains=w.group()
 for(let i=0;i<12;i++){
  const item=i%3?w.ball(0,0,0,.054,.062,.054,i%2?0xb5361f:0xe88827):w.cyl(0,0,0,.052,.19,0x98afa6)
  loose.push(item)
 }
 const cable=w.line([[0,0,0],[.04,-.4,.07],[-.13,-1,.06],[0,-1.44,0]],.016,0x19191c,mains)
 const arc=w.glow(0,-1.44,0,.92,0x92deff,1,mains)
 mains.position.set(3.73,2.76,3.35)
 let last=-1
 w.perFrame.push((t,dt,cam,s)=>{
  const age=ruins?50:s.fire
  const f=clamp((age-1.16)/1.08),fall=f*f
  fridge.rotation.z=fall*1.53
  fridge.position.y=.52*sin(fall*1.53)
  lid.rotation.y=.81*clamp((f-.33)*2)
  for(let i=0;i<loose.length;i++){
   const item=loose[i],p=clamp((age-1.67-i*.036)/1.22)
   item.visible=p>0
   item.position.set(3.21+(i%4)*.19+sin(i*17)*p*.52,.068+(1-p)*.96+Math.abs(sin(p*PI*2))*(1-p),-1.16+p*(1.74+i*.098))
   item.rotation.x=p*(i%3?6:PI*1.5)
  }
  const b=ruins?1:clamp((s.boom-.07)/.68)
  tv.position.z=1.99-b*.95
  tv.position.y=.65-.35*b*b+.1*sin(b*PI)
  tv.rotation.x=b*b*1.56;tv.rotation.z=.03*sin(b*PI)
  mains.scale.y=.02+.98*clamp((age-3)*2)
  mains.rotation.z=ruins?0:sin(t*3.1)*.15
  arc.visible=!ruins&&age>3.5&&s.fx&&sin(age*5.2)>.86
  if(!ruins&&last>=0&&dt>0){
   if(last<2.24&&age>=2.24)s.sound('impact',.58)
   if(last<3.55&&age>=3.55)s.sound('arc',.42)
  }
  last=age
 })
}
