import * as T from 'three'
import {clamp,rand,sin,paint} from './stage.js'

// Sparks propagate along wiring and ignite neighboring furniture and the ceiling.
// The middle of the hallway stays passable even after every source ignites.
export function inferno(w,{frames,blue,screen}){
 const sources=[]
 function spread(path,start,speed){
  let delay=start
  path.forEach(([x,y,z,height],i)=>{
   if(i)delay+=Math.hypot(x-path[i-1][0],z-path[i-1][2],y-path[i-1][1])/speed
   sources.push({x,y,z,height,delay})
  })
 }
 spread([[-5.87,.59,-.9,1.63],[-5.16,.31,-1.41,1.82],[-4.45,.66,-1.56,1.43],[-3.28,.03,-1.25,1.9]],-2,.76)
 spread([[-5.96,.1,1.27,2.2],[-4.9,0,1.36,1.74],[-3.6,.02,1.39,1.88]],-1,.95)
 spread([[4.84,.2,-1.58,2.35],[4.51,.81,-.33,1.64],[5.13,0,.63,1.66],[4.7,0,1.95,1.83],[4.1,.04,2.67,1.82],[4.05,.06,3.64,1.4]],-2,.84)
 spread([[.3,.69,-1.75,1.74],[1.18,.2,-1.58,1.87],[2.06,.06,-2.01,2.16],[2.84,.05,-2.02,1.36],[3.8,0,-1.8,1.4]],2,1.1)
 spread([[-.84,0,1.1,2.14],[-.24,.25,1.88,1.95],[.49,.35,1.92,1.74],[1.34,.08,2.13,1.81],[1.93,0,2.99,1.47],[1.96,0,4.03,1.77],[1.96,0,5.1,1.04]],1,.97)
 spread([[-.29,2.17,-1.54,.67],[.17,2.2,-.9,.7],[.98,2.11,-.31,.74],[1.84,2.13,.42,.75],[2.32,2.12,1.3,.77],[2.86,2.11,2.14,.74],[3.1,2.05,3.05,.75]],2.6,1.07)
 const panel=w.box(3.9,1.67,2.99,.05,.49,.53,w.mat(0x829299,'steel'))
 const discharge=w.group(3.87,1.64,2.99)
 const arc=w.glow(0,0,0,2.17,0xa3efff,1,discharge)
 const n=[0,108,156,212][w.level],geometry=new T.BufferGeometry()
 const coords=new T.BufferAttribute(new Float32Array(n*6),3)
 const colors=[],velocity=[]
 for(let i=0;i<n;i++){
  const rgb=i%4?[1,.55+.41*rand(),.11]:[.36,.84,1]
  colors.push(...rgb,...rgb.map(x=>x*.38))
  velocity.push([-.4-rand()*3.5,rand()*5.8-2.1,rand()*4.8-2.4,rand()*.20])
 }
 geometry.setAttribute('position',coords);geometry.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 const streaks=new T.LineSegments(geometry,new T.LineBasicMaterial({vertexColors:true,transparent:true,depthWrite:false,blending:T.AdditiveBlending}))
 streaks.frustumCulled=false;discharge.add(streaks)
 w.perFrame.push((t,dt,cam,s)=>{
   const u=clamp(s.arcAge/.77)
   panel.position.set(3.9-.51*u,1.67-1.635*u*u,2.99+.26*u);panel.rotation.z=u*1.57
   discharge.visible=s.fx&&s.arcAge>=0&&s.arcAge<1.33
   if(!discharge.visible)return
   arc.material.opacity=clamp(1-4*u)
   velocity.forEach(([x,y,z,delay],i)=>{
    const age=Math.max(0,s.arcAge-delay)
    for(let j=0;j<2;j++){
     const a=Math.max(0,age-j*.044)
     coords.setXYZ(2*i+j,x*a,y*a-4.91*a*a,z*a)
    }
   })
   coords.needsUpdate=true
 })
 const cable=w.group()
 for(let i=0;i<3;i++)w.line([[.23+i*.12,2.76,-2.17],[.44,2.41,-.88],[1.84+i*.08,2.44,.39],[2.47+i*.12,2.66,2.43],[3.11+i*.12,2.23,3.43],[4.04,2.73,4.06]],.014,i===2?0x73391f:0x17171b,cable)
 w.batch(cable)
 // One instanced draw per layer. Every plume gets the position and ignition time
 // of the fuel beneath it. Vertex motion keeps the work off the main thread.
 const noise=paint(128,128,c=>{
   for(let i=0;i<1200;i++){
    c.fillStyle='rgba(255,255,255,'+rand()*.36+')'
    c.beginPath();c.arc(rand()*128,rand()*128,rand()*6+1,0,Math.PI*2);c.fill()
   }
 })
 w.tex.smoke=noise
 noise.wrapS=noise.wrapT=T.RepeatWrapping
 const clock={value:0}
 function layer(smoke,count){
   const geo=new T.InstancedBufferGeometry()
   const base=w.geom.plane
   geo.setIndex(base.index);geo.setAttribute('position',base.attributes.position);geo.setAttribute('uv',base.attributes.uv)
   const fuel=[],motion=[]
   for(const s of sources)for(let i=0;i<count;i++){
    fuel.push(s.x+(rand()-.5)*.52,s.y,s.z+(rand()-.5)*.49,s.delay+rand()*.39)
    motion.push(s.height*(i?rand()*.6+.48:1),rand()*9,i/count)
   }
   geo.instanceCount=fuel.length/4
   geo.setAttribute('fuel',new T.InstancedBufferAttribute(new Float32Array(fuel),4))
   geo.setAttribute('motion',new T.InstancedBufferAttribute(new Float32Array(motion),3))
   const mat=new T.ShaderMaterial({
    uniforms:{t:clock,tex:{value:noise}},defines:smoke?{SMOKE:1}:{},
    transparent:true,depthWrite:false,
    vertexShader:`attribute vec4 fuel;attribute vec3 motion;uniform float t;
     varying vec2 st;varying float phase,life,opacity;
     void main(){
      st=uv;phase=motion.y+t*3.;
      life=fract(t*.23+motion.z+motion.y*.14);
      opacity=smoothstep(0.,.91,t-fuel.w);
      vec3 p=fuel.xyz;vec2 dim;
      #ifdef SMOKE
       p.y=min(2.51,p.y+.58+life*2.23);
       p.x+=life*(.4+.39*sin(phase*.34));p.z+=.43*life;
       dim=vec2(1.1+life*1.26,.9+life*.8);
       opacity*=sin(life*3.14159)*.64;
      #else
       float h=motion.x*(1.08+.11*sin(phase*1.83)+.06*sin(phase*3.17))*opacity;
       dim=vec2(.69+.25*h,h);p.y+=.46*h;
      #endif
      vec4 eye=modelViewMatrix*vec4(p,1.);
      opacity*=smoothstep(.26,1.,-eye.z);
      eye.xy+=position.xy*dim;
      gl_Position=projectionMatrix*eye;
      if(opacity<.006)gl_Position=vec4(2.,2.,2.,1.);
     }`,
    fragmentShader:`uniform sampler2D tex;varying vec2 st;varying float phase,life,opacity;
     void main(){
      vec2 q=st-.5;
      float n=texture2D(tex,st*.72+vec2(phase*.03,-phase*.12)).a;
      #ifdef SMOKE
       float mask=1.-smoothstep(.06,.5,length(q)+.12*(.5-n));
       gl_FragColor=vec4(mix(vec3(.32,.23,.18),vec3(.082,.074,.085),life),opacity*mask*(.3+.9*n));
      #else
       float y=st.y;
       float x=abs(q.x+(.063*sin(phase+y*9.)+.04*sin(2.7*phase+y*14.))*y+.13*(n-.52));
       float edge=x*2.35+y*.96+.19*(.5-n)+.085*sin(x*20.+phase);
       float a=(1.-smoothstep(.64,1.,edge))*smoothstep(0.,.12,y)*(1.-smoothstep(.73,.99,y));
       vec3 color=mix(vec3(1.,.14,.008),vec3(1.,.63,.06),1.-smoothstep(.37,.93,edge));
       color=mix(color,vec3(1.,.985,.72),1.-smoothstep(.22,.55,edge));
       gl_FragColor=vec4(color,a*opacity*.95);
      #endif
     }`
   })
   const mesh=w.mesh(geo,mat,0,0,0);mesh.frustumCulled=false;mesh.renderOrder=smoke?4:3
   return mesh
 }
 layer(false,w.level+2)
 const smoke=layer(true,w.level*2+1)
 const sparks=new T.BufferGeometry(),xyz=new Float32Array(sources.length*(6+6*w.level)*3)
 const points=new T.BufferAttribute(xyz,3);sparks.setAttribute('position',points)
 const embers=new T.Points(sparks,new T.PointsMaterial({color:0xffcd62,size:.025,transparent:true,depthWrite:false}))
 embers.frustumCulled=false;embers.renderOrder=5;w.scene.add(embers)
 blue.color.set(0xff5a0b)
 const bedroom=w.light(-4.9,1.26,-.84,0xff6a1c,6,4.7)
 let burst=false
 w.heatAt=(x,z,time)=>{
   let heat=0
   for(const s of sources){
    if(s.y>2||time<=s.delay)continue
    const distance=(s.x-x)**2+(s.z-z)**2
    // Confine heat from the rack to the side of the corridor. The stone
    // threshold beyond the last hook is a safe place to use the door.
    const radius=s.z>2.4?.81:1.27
    heat=Math.max(heat,clamp(1-distance/(radius*radius))*clamp((time-s.delay)*1.45))
   }
   return heat
 }
 w.perFrame.push((t,dt,cam,state)=>{
  const age=state.fire
  clock.value=age
  const pulse=state.fx?sin(t*9)*.78+.49*sin(28*t):0
  bedroom.intensity=6+pulse
  blue.intensity=1.7+(6+pulse)*clamp((age-1.67)*.87)
  state.intensity=clamp(.25+age*.069)
  smoke.visible=true
  if(state.boom<.68){burst=false;screen.visible=true}
  if(state.boom>=.68){
    screen.visible=false
    if(!burst&&state.boom<1)state.sound('tv_burst',.45)
    burst=true
  }
  for(let i=0;i<frames.length;i++){
    const f=clamp((age-1-i*1.24)*1.3),m=frames[i]
    m.position.y=1.65-1.58*f*f;m.rotation.x=-1.56*f;m.rotation.z=f*.65;m.scale.setScalar(1-clamp((age-3.5-i*1.24)/2))
  }
  embers.visible=state.fx
  if(!state.fx)return
  for(let i=0;i<points.count;i++){
    const s=sources[i%sources.length],f=(age*(.52+i%7*.041)+i*.618)%1
    points.setXYZ(i,s.x+.43*sin(i+f*4),age>s.delay?s.y+f*2.68:-2,s.z+.39*sin(i*71+f*7))
  }
  points.needsUpdate=true
 })
}
