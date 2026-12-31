import * as T from 'three'
import {outSky} from './north.js'
import {v,rand,clamp,sin,cos,PI} from './stage.js'
export function yard(w){
 outSky(w,true)
 const g=w.group()
 w.box(0,-.09,0,100,.17,100,0x2f5746,g)
 w.box(0,.001,-4.2,76,.02,4,0x323d49,g)
 for(let i=-12;i<12;i++){
  w.box(i*1.85,.023,-4.2,1,.02,.09,0xcab7a0,g)
  w.box(i*1.85,.08,-2.11,1.83,.16,.23,0x858789,g)
  w.box(i*1.85,.06,-1.55,1.83,.12,.9,0x6a7377,g)
 }
 for(let i=-2;i<=2;i++){
  let x=i*8,ht=5+rand()*6
  w.box(x,ht/2,-11,7.4,ht,5.5,0x675a58,g)
  for(let n=0;n<5;n++)for(let j=1;j<ht-.5;j+=1.86){
    w.box(x+n*1.35-2.7,j,-8.2,.86,1.16,.19,0x25374a,g)
    if(rand()>.45)for(let k of [-.18,.18])w.box(x+n*1.35-2.7+k,j,-8.08,.31,.98,.04,w.lit(rand()>.5?0xe9b474:0x87b5cc),g)
  }
 }
 for(let side of [-1,1]){
  w.cyl(side*3,1.84,-1.1,.052,3.68,0x253949,g)
  w.ball(side*3,3.62,-1.1,.18,.3,.18,w.lit(0xffe2a1),g);w.glow(side*3,3.62,-1.08,2,0xffb14b,.79,g);w.light(side*3,3.4,-1.08,0xffbc6a,9,8)
  for(let i=0;i<5;i++){
    let x=side*(5.3+rand()*5),z=rand()*9-4
    w.cyl(x,2.6,z,.18,5.2,0x31281f,g)
    for(let j=0;j<6;j++)w.mesh(new T.DodecahedronGeometry(1.42),j%2?0x294d47:0x193637,x+rand()*2-1,4+rand()*2,z+rand()*2-1,g)
  }
 }
 let verts=[]
 for(let i=0;i<4300;i++){
  const x=rand()*9-4.5,z=rand()*4-1,h=rand()*.18+.06
  verts.push(x,0,z,x+.021,0,z,x+rand()*.1-.05,h,z+.07)
 }
 let grass=new T.BufferGeometry();grass.setAttribute('position',new T.Float32BufferAttribute(verts,3));grass.computeVertexNormals();w.mesh(grass,0x528454,0,0,0,g)
 w.batch(g)
 // Seal silhouette in the sky. Each point travels independently, then the lines join it.
 const silhouette=[[-4,-.9],[-3.45,-.04],[-2.95,.05],[-2.38,.79],[-1.57,1.01],[-.64,.86],[.16,.43],[.86,.17],[1.74,-.07],[2.73,-.7],[3.66,-.23],[4.36,-.35],[3.56,-.99],[4.19,-1.4],[3.13,-1.41],[2.56,-1.16],[1.06,-1.53],[-.31,-1.58],[-1.08,-1.36],[-1.86,-1.98],[-1.71,-1.19],[-2.94,-1.23],[-3.8,-1.12],[-2.63,.13],[-1.13,-.66]]
 const stars=silhouette.map(([x,y])=>({p:v(0,0,0),from:v(rand()*22-11,10,rand()*17-12),to:v(x*.91,10,-.66+y)}))
 const starGeo=new T.BufferGeometry(),points=new T.Float32BufferAttribute(new Float32Array(stars.length*3),3)
 starGeo.setAttribute('position',points)
 const colors=stars.flatMap((_,i)=>i===23?[1,.52,.14]:[.45,.79,1])
 starGeo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 const halos=new T.Points(starGeo,new T.PointsMaterial({size:1.32,map:w.halo,vertexColors:true,transparent:true,depthWrite:false,blending:T.AdditiveBlending}))
 const cores=new T.Points(starGeo,new T.PointsMaterial({size:.127,color:0xfffefa}))
 halos.frustumCulled=cores.frustumCulled=false
 w.scene.add(halos,cores)
 const links=[]
 for(let i=0;i<23;i++)links.push(i,(i+1)%23)
 links.push(20,24,24,18)
 const geo=new T.BufferGeometry().setFromPoints(links.map(i=>stars[i].to))
 const lines=new T.LineSegments(geo,new T.LineBasicMaterial({color:0xb4f5ff,transparent:true}));w.scene.add(lines)
 w.perFrame.push((t,dt,cam,state)=>{
   const a=clamp(state.age/3.6),f=a*a*(3-2*a)
   cam.position.set(0,1.54-1.31*f,.1);cam.rotation.set(-.1+f*1.55,0,state.fx?.09*sin(PI*f):0,'YXZ')
   stars.forEach(({p,from,to},i)=>{
    let n=clamp((state.age-3-i*.038)/3)
    p.lerpVectors(from,to,n*n*(3-2*n));points.setXYZ(i,p.x,p.y,p.z)
   })
   points.needsUpdate=true;halos.material.opacity=.82+.12*sin(t*2)
   lines.material.opacity=.88*clamp((state.age-6.8)/1.5)
 })
}
