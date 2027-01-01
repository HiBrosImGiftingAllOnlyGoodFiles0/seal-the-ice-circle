import * as T from 'three'
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import {finishSurface} from './materials.js'
import props from '../assets/props.json'
export const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), v=(x,y,z)=>new T.Vector3(x,y,z)
export const {sin,cos,PI,abs}=Math
let seed=112
export function rand(){seed=(seed*16807)%2147483647;return seed/2147483647}
export function paint(w,h,fn){
 const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h)
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=2;return t
}
function grain(c,w,h,level){
 let a=c.getImageData(0,0,w,h),b=a.data
 for(let i=0;i<b.length;i+=4){let n=(rand()-.5)*level;b[i]+=n;b[i+1]+=n;b[i+2]+=n}
 c.putImageData(a,0,0)
}
function surface(kind,size){
 const map=paint(size,size,c=>{
  const w=512,h=512
  c.scale(size/512,size/512)
  c.fillStyle={steel:'#c9d2d3',char:'#3a2b25',oak:'#b88b66',ice:'#87baca',tile:'#94bdbd',wall:'#f5e9d7',rug:'#955b44',sea:'#255675',fabric:'#aeccc8'}[kind];c.fillRect(0,0,w,h)
  if(kind==='oak'){
    for(let i=0;i<8;i++){
      c.fillStyle='rgba(77,37,15,'+rand()*.28+')';c.fillRect(0,i*64,512,64)
      c.fillStyle='#35190499';c.fillRect(0,i*64,512,2);c.fillRect(rand()*512,i*64,2,64)
      c.fillStyle='#ffeecc75';c.fillRect(0,i*64+2,512,1)
      for(let k=0;k<100;k++){let x=rand()*512,y=rand()*58+64*i+4;c.fillStyle=rand()<.6?'#290c001d':'#fff4d623';c.fillRect(x,y,rand()*162,rand()*1.7)}
    }
  }
  if(kind==='tile')for(let i=0;i<w;i+=64)for(let j=0;j<w;j+=64){c.fillStyle='rgba(46,83,83,'+rand()*.24+')';c.fillRect(i,j,64,64);c.strokeStyle='#40616a';c.lineWidth=3;c.strokeRect(i,j,64,64);c.strokeStyle='#deffff';c.lineWidth=1;c.strokeRect(i+2,j+2,60,60)}
  if(kind==='rug')for(let i=0;i<12;i++){c.lineWidth=1+rand()*4;c.strokeStyle=i%2?'#311931bb':'#eed5a7';c.strokeRect(i*5,i*5,w-10*i,w-10*i);if(i>4){c.save();c.translate(256,256);c.rotate(PI/4);let d=i*12;c.strokeRect(-d,-d,2*d,2*d);c.restore()}}
  if(kind==='fabric'||kind==='rug')for(let i=0;i<512;i+=3){c.fillStyle='#000a1525';c.fillRect(i,0,1,512);c.fillRect(0,i,512,1)}
  if(kind==='ice'||kind==='sea'){
    for(let i=0;i<4700;i++){let x=rand()*w,y=rand()*w;c.fillStyle=i%2?'#e2ffff1c':'#01223a22';c.fillRect(x,y,rand()*58,rand()*3)}
    if(kind==='ice')for(let j=0;j<48;j++){
      let x=rand()*512,y=rand()*512,a=rand()*6.28
      c.beginPath();c.moveTo(x,y);for(let i=0;i<9;i++){a+=rand()-.5;x+=cos(a)*rand()*18;y+=sin(a)*rand()*18;c.lineTo(x,y)}
      c.strokeStyle=rand()<.4?'#22496b55':'#defcffad';c.lineWidth=rand()*1.7;c.stroke()
    }
  }
  if(kind==='steel'){
    const reflection=c.createLinearGradient(0,0,w,0)
    for(const [offset,color] of [[0,'#72848a'],[.09,'#bac4c2'],[.4,'#f1eee3'],[.8,'#bdc4bb'],[1,'#97a8a9']])reflection.addColorStop(offset,color)
    c.fillStyle=reflection;c.fillRect(0,0,w,h)
    for(let i=0;i<1500;i++){
      c.fillStyle=rand()<.48?'#fafffc35':'#2432331c'
      c.fillRect(rand()*w,rand()*h,120*rand(),.85)
    }
  }
  if(kind==='char'||kind==='wall'){
   for(let i=0;i<130;i++){
    let x=rand()*512,y=rand()*512,r=rand()*79+6
    const smokey=c.createRadialGradient(x,y,0,x,y,r)
    smokey.addColorStop(0,kind==='char'?'#100d0bbf':'#82663f1a')
    smokey.addColorStop(1,'#74513a00');c.fillStyle=smokey;c.fillRect(x-r,y-r,r*2,r*2)
   }
   const rows=kind==='char'?260:22
   for(let i=0;i<rows;i++){
    const x=rand()*w,y=rand()*h
    c.beginPath();c.moveTo(x,y);c.lineTo(x+4,y+11);c.lineTo(x+1,y+19);c.lineTo(x+6,y+28)
    c.lineWidth=rand()*2;c.strokeStyle=kind==='char'?(i%8?'#080709ae':'#ff691d9a'):'#5c4c3642';c.stroke()
   }
   if(kind==='wall'){
    for(let i=0;i<512;i+=32){c.fillStyle='#59493712';c.fillRect(i,0,3,512)}
    const vignette=c.createLinearGradient(0,0,0,512)
    vignette.addColorStop(0,'#23180950');vignette.addColorStop(.14,'#23180900');vignette.addColorStop(.7,'#23180900');vignette.addColorStop(1,'#2318095c')
    c.fillStyle=vignette;c.fillRect(0,0,w,h)
   }
  }
  grain(c,size,size,kind==='wall'?16:31)
 })
 map.wrapS=map.wrapT=T.RepeatWrapping;return map
}
export function label(str,bg='#132430',fg='#ddfcf8',size=70){
 return paint(512,192,c=>{c.fillStyle=bg;c.fillRect(0,0,512,192);c.fillStyle=fg;c.textAlign='center';c.textBaseline='middle';c.font='bold '+size+'px monospace';c.fillText(str,256,97,482)})
}
const palette={skin:0xd0d9d5,belly:0xfff4dc,nose:0x252330,flipper:0x8ca9b1,eye:0x07121c,highlight:0xffffff,cloth:0x72969c,fold:0x48666c,ivory:0xf6e8cd,chrome:0xa8c2c6,wood:0x895b40,black:0x12202a,cavity:0x526872,rim:0xcfddde}
export class Stage{
 constructor(scene){
  this.surfaceData=new Map();this.materialJobs=[];this.disposed=false;this.scene=scene; this.blocks=[];this.mats=new Map();this.tex={};this.perFrame=[];this.shapes={}
  this.geom={spot:new T.OctahedronGeometry(1),box:new T.BoxGeometry(),ball:new T.SphereGeometry(1,18,12),cyl:new T.CylinderGeometry(1,1,1,12),plane:new T.PlaneGeometry()}
  this.root=new T.Group();scene.add(this.root)
  this.halo=paint(128,128,c=>{let g=c.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'white');g.addColorStop(.18,'#ffffff92');g.addColorStop(.45,'#ffffff39');g.addColorStop(1,'#ffffff00');c.fillStyle=g;c.fillRect(0,0,128,128)})
 }
 mat(color,kind='',repeat=1,shiny=0){
  if(color?.isMaterial)return color
  const key=[color,kind,repeat,shiny].join('/')
  if(this.mats.has(key))return this.mats.get(key)
  let o={color,side:T.DoubleSide}
  const hd=finishSurface(this,o,kind,repeat)
  if(!hd && kind && kind!=='lit'){
    const tex=this.tex[kind]??=surface(kind,this.textureSize);o.map=tex
    if(repeat!==1){o.map=tex.clone();o.map.repeat.set(...(Array.isArray(repeat)?repeat:[repeat,repeat]))}
  }
  if(!hd&&o.map&&this.level===3&&['steel','ice','char','fabric','oak'].includes(kind)){
    o.bumpMap=o.map
    o.bumpScale=kind==='ice'?.026:.012
  }
  const m=hd&&this.level>1?new T.MeshStandardMaterial(o):kind==='lit'?new T.MeshBasicMaterial(o):this.level===1&&o.map&&!shiny&&!hd?new T.MeshLambertMaterial(o):new T.MeshPhongMaterial({...o,shininess:shiny||8,specular:shiny?0x657b85:0x101010})
  this.mats.set(key,m);return m
 }
 lit(c){return this.mat(c,'lit')}
 group(x=0,y=0,z=0,parent=this.root){const g=new T.Group();parent.add(g);g.position.set(x,y,z);return g}
 mesh(geo,mat,x,y,z,parent=this.root){
  const m=new T.Mesh(geo,this.mat(mat));parent.add(m);m.position.set(x,y,z);return m
 }
 box(x,y,z,w,h,d,m,p){let b=this.mesh(this.geom.box,m,x,y,z,p);b.scale.set(w,h,d);return b}
 ball(x,y,z,w,h,d,m,p){let b=this.mesh(this.geom.ball,m,x,y,z,p);b.scale.set(w,h,d);return b}
 cyl(x,y,z,r,h,m,p){let b=this.mesh(this.geom.cyl,m,x,y,z,p);b.scale.set(r,h,r);return b}
 pic(x,y,z,w,h,map,p,ry=0){let b=this.mesh(this.geom.plane,new T.MeshBasicMaterial({map,side:T.DoubleSide}),x,y,z,p);b.scale.set(w,h,1);b.rotation.y=ry;return b}
 line(pts,r,m,p){return this.mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(t=>v(...t))),Math.max(8,pts.length*2),r,6),m,0,0,0,p)}
 light(x,y,z,color,power,range,parent=this.root){const l=new T.PointLight(color,power,range,1.55);l.position.set(x,y,z);parent.add(l);return l}
 glow(x,y,z,size,color,opacity=.65,p=this.root){
  const s=new T.Sprite(new T.SpriteMaterial({map:this.halo,color,transparent:true,opacity,depthWrite:false,blending:T.AdditiveBlending}));s.scale.set(size,size,1);s.position.set(x,y,z);p.add(s);return s
 }
 shadow(x,z,w,d,y=.012,p){
  let s=this.mesh(this.geom.plane,new T.MeshBasicMaterial({map:this.halo,transparent:true,depthWrite:false,color:0x010c10,opacity:.97,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2}),x,y,z,p);s.rotation.x=-PI/2;s.scale.set(w,d,1);return s
 }
 obstacle(x,z,w,d){this.blocks.push([x-w/2,x+w/2,z-d/2,z+d/2])}
 prop(name,x,y,z,scale=1,ry=0,parent,colors={}){
  let g=this.group(x,y,z,parent);g.rotation.y=ry;g.scale.setScalar(scale)
  for(const [part,{v:vertices,i}] of Object.entries(props[name])){
    const k=name+'/'+part
    if(!this.shapes[k]){
      const geo=new T.BufferGeometry()
      geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));geo.setIndex(i);geo.computeVertexNormals()
      {
        // Merged figurines can later acquire a metal material. Keep UVs on every part.
        const uv=[]
        for(let j=0;j<vertices.length;j+=3)uv.push((vertices[j]+.39*vertices[j+2])*1.6,(vertices[j+1]+.83*vertices[j+2])*1.6)
        geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
      }
      this.shapes[k]=geo
    }
    let m=colors[part]||this.mat(palette[part],['cloth','fold'].includes(part)?'fabric':'',1,['chrome','eye','nose'].includes(part)?64:0)
    this.mesh(this.shapes[k],m,0,0,0,g)
  }
  return g
 }
 seal(x,y,z,s=1,yaw=0,parent=this.root,adult=false){
  const g=this.group(x,y,z,parent),torso=this.group(0,0,0,g);g.scale.setScalar(s);g.rotation.y=yaw
  this.prop('seal_body',0,0,0,1,0,torso,{skin:adult?0x647b8b:0xd5dbd5,highlight:this.lit(0xfcffff)})
  const fins=[]
  for(const sign of [-1,1]){
    const fin=this.prop('seal_flipper',sign*.16,.117,.12,1,-sign*1.15,g)
    fin.rotation.order='YXZ';fin.rotation.x=.24;fins.push(fin)
    this.prop('seal_tail',sign*.025,.10,-.43,1,-sign*.41,torso)
    for(let i=0;i<4;i++)this.line([[sign*.068,.238-i*.01,.62],[sign*.135,.258-i*.019,.628],[sign*(.19+i*.014),.27-i*.026,.60]],.0019,0xc8bbc1,torso)
    for(let k=0;k<10;k++){
      const a=rand()*.8+.4,b=rand()*.38-.15
      this.mesh(this.geom.spot,adult?0x4a616e:0x9cacaf,sign*.21*cos(a),.21+.191*sin(a),b,torso).scale.set(.025,.009,.028)
    }
  }
  this.batch(torso)
  this.perFrame.push(t=>{torso.scale.y=1+sin(t*2.4+x)*.027;torso.rotation.z=sin(t*1.5+x)*.018;fins.forEach((f,i)=>f.rotation.x=.22+.1*sin(t*3+i))})
  return g
 }
 // Only batch rigid parts. Merge untextured colors into a single vertex color buffer.
 batch(group){
  const sets=new Map()
  group.updateWorldMatrix(true,true)
  const inverse=group.matrixWorld.clone().invert()
  group.traverse(m=>{
   if(!m.isMesh||m.material.transparent||m.userData.dynamic)return
   const keyed=m.material.map||!m.material.isMeshPhongMaterial
   const key=keyed?m.material:'solid'
   if(!sets.has(key))sets.set(key,[])
   sets.get(key).push(m)
  })
  for(const [key,set] of sets){
   if(set.length<2)continue
   const parts=set.map(m=>{
    const geo=m.geometry.clone()
    geo.applyMatrix4(new T.Matrix4().multiplyMatrices(inverse,m.matrixWorld))
    if(key==='solid'){
     if(!geo.attributes.uv){
      const p=geo.attributes.position,coords=[]
      for(let i=0;i<p.count;i++)coords.push(p.getX(i)+.39*p.getZ(i),p.getY(i)+.83*p.getZ(i))
      geo.setAttribute('uv',new T.Float32BufferAttribute(coords,2))
     }
     const count=geo.attributes.position.count
     const colors=new Float32Array(count*3)
     for(let i=0;i<count;i++)m.material.color.toArray(colors,i*3)
     geo.setAttribute('color',new T.BufferAttribute(colors,3))
    }
    if(!geo.index){
     const indices=Array.from({length:geo.attributes.position.count},(_,i)=>i)
     geo.setIndex(indices)
    }
    return geo
   })
   const merged=mergeGeometries(parts)
   if(merged){
    const mat=key==='solid'?new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}):key
    set.forEach(m=>m.removeFromParent())
    this.mesh(merged,mat,0,0,0,group)
   }
   parts.forEach(g=>g.dispose())
  }
 }
 dispose(){
  this.disposed=true
  for(const entry of this.surfaceData.values())for(const t of entry.maps.values())t.dispose()
  this.surfaceData.clear()
  let mats=new Set(this.mats.values()),geos=new Set([...Object.values(this.shapes),...Object.values(this.geom)])
  this.scene.traverse(o=>{if(o.material)mats.add(o.material);if(o.geometry)geos.add(o.geometry)})
  for(let m of mats){m.map?.dispose();m.bumpMap?.dispose();m.normalMap?.dispose();m.roughnessMap?.dispose();m.dispose()}geos.forEach(g=>g.dispose());Object.values(this.tex).forEach(t=>t.dispose());this.halo.dispose()
  this.mirror?.dispose();this.shadowLight?.shadow.dispose();this.scene.clear();this.scene.fog=null
 }
}
