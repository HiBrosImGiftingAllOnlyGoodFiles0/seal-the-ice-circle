import * as T from 'three'
import {rand,cos,sin,PI} from './stage.js'
import {strips,limits,widthAt,heave,rim,fracture} from './leads.js'
export {widthAt}
export function fjord(w,g){
 const noise=w.tex.polar=new T.TextureLoader().load(POLAR_IMAGE)
 noise.wrapS=noise.wrapT=T.RepeatWrapping
 const uniforms={swimmer:{value:new T.Vector2()},seconds:{value:0},weatherMap:{value:noise}}
 function shader(sea){
  return new T.ShaderMaterial({uniforms,side:sea?T.DoubleSide:T.BackSide,depthWrite:sea,
   vertexShader:'varying vec3 pos;uniform float seconds;void main(){pos=(modelMatrix*vec4(position,1.)).xyz;'+(sea?'pos.y+=.08*sin(pos.x*.91+pos.z*.48+seconds*1.91)+.045*sin(pos.z*1.22-seconds*1.6);':'')+'gl_Position=projectionMatrix*viewMatrix*vec4(pos,1.);}',
   fragmentShader:'varying vec3 pos;'+POLAR_SHADER+'\nvoid main(){ vec3 d=normalize(pos-cameraPosition); d.z=-d.z; gl_FragColor=vec4('+(sea?'sea(pos*vec3(1.,1.,-1.),-d)':'cameraPosition.y<-.54?abyss(d):horizon(d)')+',1.);}'})
 }
 const dome=w.mesh(new T.SphereGeometry(158,36,21),shader(false),0,0,0)
 dome.renderOrder=-10
 const sea=w.mesh(new T.PlaneGeometry(150,150,w.level===1?106:192,w.level===1?106:192),shader(true),0,-.46,-5)
 sea.rotation.x=-PI/2
 const s=w.scene
 s.background=new T.Color(0x96b5c9);s.fog=new T.FogExp2(0x615974,.035)
 s.add(new T.HemisphereLight(0xa1b4de,0x405277,1.31))
 const sun=new T.DirectionalLight(0xffb584,1.36);sun.position.set(6,7,-9);s.add(sun)
 const positions=[],uv=[]
 function triangle(a,b,c){
  for(const p of [a,b,c]){positions.push(...p);uv.push(p[0]/4,(p[2]+p[1])/4)}
 }
 function lip(x,z){
   return [x,.043*sin(x*4.8+z*2.9)+.024*sin(x*3-z*3)+.013*cos(14*x-9*z),z+fracture(x)]
 }
 function across(l,r,fn){
   let a=l
   for(let i=Math.floor(4*l)+1;i<4*r;i++){fn(a,i*.25);a=i*.25}
   fn(a,r)
 }
 function wall(a,b){
   if(a[2]===b[2]){
    const z=a[2]
    across(Math.min(a[0],b[0]),Math.max(a[0],b[0]),(u,v)=>edge(lip(u,z),lip(v,z)))
   }else edge(lip(a[0],a[2]),lip(b[0],b[2]))
 }
 function edge(a,b){
   const n=Math.max(2,Math.ceil(Math.hypot(a[0]-b[0],a[2]-b[2])*3))
   let prev
   for(let i=0;i<=n;i++){
     const x=a[0]+(b[0]-a[0])*i/n,z=a[2]+(b[2]-a[2])*i/n,q=x*17+z*42
     const off=i&&i<n?.094*sin(q):0
     const cur=[[x,a[1]+(b[1]-a[1])*i/n,z],[x+off,-.16+.07*cos(q),z-off],[x-off,-.32+.08*sin(q),z+off],[x,-.96,z]]
     if(i)for(let j=0;j<3;j++){
       triangle(prev[j],cur[j],cur[j+1]);triangle(prev[j],cur[j+1],prev[j+1])
     }
     prev=cur
   }
 }
 for(let k=0;k<strips.length;k++){
   const row=strips[k],[u,v]=row
   if(u===-7.5)continue
   for(let z=u;z<v;z+=.5){
     const [l,r]=limits(row,z),[L,R]=limits(row,z+.5)
     const a=[l,0,z],b=[r,0,z],c=[R,0,z+.5],d=[L,0,z+.5]
     across(Math.min(l,L),Math.max(r,R),(x,X)=>{
       const f=q=>lip(Math.min(r,Math.max(l,q)),z)
       const h=q=>lip(Math.min(R,Math.max(L,q)),z+.5)
       triangle(f(x),h(x),h(X));triangle(f(x),h(X),f(X))
     })
     wall(a,d);wall(c,b)
   }
   for(const [z,next] of [[u,k-1],[v,k+1]]){
     const [l,r]=limits(row,z),other=strips[next]
     if(other&&(other[0]===z||other[1]===z)){
       const [L,R]=limits(other,z)
       if(l<L)wall([l,0,z],[L,0,z])
       if(r>R)wall([R,0,z],[r,0,z])
     }else wall([l,0,z],[r,0,z])
   }
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.computeVertexNormals()
 w.mesh(geo,w.mat(0xc6e5ee,'ice',1,64),0,0,0)
 // Flat normals on fault faces, bright caps and a deep blue waterline.
 function ridges(layers,peak){
  const verts=[],maps=[],colors=[]
  function add(...points){
   for(const [x,y,z,c] of points){
    verts.push(x,y,z);maps.push(.42*x-.31*y,.43*z+.3*y)
    colors.push(.22+.78*c,.61+.39*c,.8+.2*c)
   }
  }
  for(let i=0;i<layers[0].length;i++){
   const j=(i+1)%layers[0].length
   for(let l=1;l<layers.length;l++){
    const low=layers[l-1],hi=layers[l]
    add(low[i],hi[i],hi[j]);add(low[i],hi[j],low[j])
   }
   const top=layers[layers.length-1]
   add(top[j],top[i],peak)
  }
  const shape=new T.BufferGeometry()
  for(const [key,arr,size] of [['position',verts,3],['uv',maps,2],['color',colors,3]])
   shape.setAttribute(key,new T.Float32BufferAttribute(arr,size))
  shape.computeVertexNormals()
  return shape
 }
 const glaze=w.mat(0xe2faff,'ice',1,48).clone()
 glaze.vertexColors=true
 const raftShape=ridges([0,1,2,3,4].map(l=>rim.map(([x,z],i)=>{
  const k=[1.06,.92+.1*sin(i*4),1,.66,.32][l]
  const y=[-1,-.22+.08*cos(i*5),.034+.096*sin(i*2.5),.074+.04*cos(i*3),.062][l]
  return [x*k,y,(z+6.75)*k,[0,.14,.8,.98,1][l]]
 })),[0,.091,0,1])
 const raft=w.mesh(raftShape,glaze,0,0,-6.75)
 w.perFrame.push(t=>{raft.position.y=heave(t)})
 function spire(tall){
  const n=tall?16:10,twist=rand()-.5,rows=[[],[],[],[],[]]
  for(let i=0;i<n;i++){
    const a=i*2*PI/n,r=.65+rand()*.55,x=cos(a)*r,z=sin(a)*r
    const h=.54+.31*rand()+.23*cos(a+twist*6)
    const at=(k,y,c)=>[x*k+y*twist,y,z*k+y*.2,c]
    rows[0].push([x,-1,z,0]);rows[1].push(at(1.06,.08,.07))
    rows[2].push(at(.78+rand()*.31,.33*h,.18))
    rows[3].push(at(tall?.54+rand()*.36:.93,.76*h,.44))
    rows[4].push(at(tall?.34:.62,h,.95))
  }
  return ridges(rows,[twist,1.14,.2,1])
 }
 const shapes=Array.from({length:12},(_,i)=>spire(i<6))
 function crag(x,z,r,h){
   const m=w.mesh(shapes[Math.floor(rand()*6)],glaze,x,-.46,z,g)
   m.rotation.y=rand()*6.28;m.scale.set(r,h,r*.81)
 }
 for(const [x,z,r,h] of [[-10,-2,3.8,7],[10,-7,3.1,6],[-12,-13,3.9,6],[11,-21,4,7],[-9,-25,3.6,8]]){
   crag(x,z,r,h);crag(x-1.9,z+1,r*.65,h*.54);crag(x+1.7,z-1,r*.7,h*.73)
 }
 for(let i=0;i<82;i++){
  const a=rand()*6.28,r=20+rand()*40,h=2+rand()*(r/4)
  if(cos(a)<-.94&&Math.abs(sin(a))<.24)continue
  crag(r*sin(a),r*cos(a)-6,2+rand()*5,h)
 }
 const fleets=[]
 for(let j=0;j<6;j++){
  const pack=w.group();fleets.push(pack)
  for(let i=0;i<14+w.level*6;i++){
   const z=rand()*42-28,r=.13+rand()*1.13
   const x=(i%2?-1:1)*(widthAt(z)+r+3.54+rand()*14)
   const p=w.mesh(shapes[6+(i+j)%6],glaze,x,-.45,z,pack)
   p.scale.set(r,i%5?.23+.35*rand():.75+rand()*1.45,r*(.78+rand()*.6))
   p.rotation.y=rand()*PI
  }
  w.batch(pack)
 }

 w.perFrame.push((t,dt,cam)=>{
  const under=cam.position.y<-.54
  sea.visible=!under
  g.visible=!under
  for(const pack of fleets)pack.visible=!under
  s.fog.color.set(under?0x07354b:0x615974)
  s.fog.density=under?.378:.035+.006*sin(t*.81)
  if(w.pup)uniforms.swimmer.value.set(w.pup.position.x,-w.pup.position.z)
  uniforms.seconds.value=t;dome.position.copy(cam.position)
  raft.visible=!under
  fleets.forEach((p,i)=>{p.position.set(.31*sin(t*.66+i),.157*cos(t*1.83+i),.31*cos(t*.35+i))})
 })
}
