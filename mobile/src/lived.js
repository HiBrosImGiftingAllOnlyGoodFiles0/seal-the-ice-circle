import {sin,cos,PI,paint} from './stage.js'
import * as T from 'three'

export function livedIn(w,g,burn,wood,dark,metal,brass){
 const b=(...a)=>w.box(...a,g),c=(...a)=>w.cyl(...a,g)
 const ink=0x182431,cream=0xe8dfc1,canvas=w.mat(0x71868c,'fabric')
 const leather=w.mat(0x553733,'fabric'),scorch=burn?w.mat(0x756759,'char'):dark
 const colors=[0xb26942,0x4f7384,0xe9d1a1,0x4b7d71,0xb7a888]
 // Narrow vestibule with recessed entry storage. All the tall pieces have collision.
 function cabinet(x,z,h,d){
  b(x,h/2,z,.43,h,d,scorch);w.obstacle(x,z,.43,d);w.shadow(x,z,.99,d*1.43,.021,g)
  for(let i of [-1,1]){
   b(x+.22,h*.5,z+i*d*.247,.026,h-.11,d*.47,wood)
   b(x+.257,h*.57,z+i*.082,.05,.18,.03,brass)
  }
 }
 if(!burn)cabinet(2.11,3.02,2.53,1.1)
 else {
  // The cabinet has burned away. Keep the impact zone against the wall clear.
  b(1.9,1.15,3.02,.036,2.3,1.09,scorch)
  for(let i=0;i<7;i++)b(1.98,.018+i*.006,2.6+i*.14,.2,.036,.11,scorch)
 }
 cabinet(2.11,5.74,.54,.54)
 b(3.89,.18,6.78,.42,.36,.51,dark);b(3.89,.377,6.78,.46,.065,.51,wood)
 w.obstacle(3.89,6.78,.42,.51)
 for(let i=0;i<4;i++){
  const z=6.58+.114*i
  b(3.673,.20,z,.015,.23,.104,ink)
  w.ball(3.59,.16,z,.097,.049,.049,i<2?leather:canvas,g)
 }
 b(3.91,1.21,5.99,.38,2.42,1.07,dark);w.obstacle(3.91,5.99,.38,1.07)
 for(let k=0;k<6;k++){
  b(3.698,.21+k*.39,5.99,.06,.351,.97,wood)
  b(3.64,.24+k*.39,5.99,.057,.028,.19,brass)
 }
 // Return wall and lintel visually separate the kitchen and sitting room.
 b(1.96,1.31,1.89,.28,2.62,.99,w.mat(0xafb9b6,'wall'))
 w.obstacle(1.96,1.89,.28,.99)
 b(3.16,2.476,1.89,2.29,.41,.22,scorch)
 for(let i of [0,1])b(1.96,.077+i*2.37,1.89,.33,.15,1.06,dark)
 // Tea table, two cups, novel with a ribbon and the previous night's film.
 b(.46,.409,.889,1.33,.068,.593,wood)
 for(let x of [-.095,1.01])for(let z of [.68,1.1])b(x,.19,z,.058,.38,.063,dark)
 w.obstacle(.46,.889,1.33,.593);w.shadow(.46,.889,2.24,1.44,.031,g)
 for(let k=0;k<3;k++)b(.28,.46+.021*k,.84,.31,.024,.21,k===1?cream:0x824838).rotation.y=-.17
 b(.29,.51,.977,.018,.006,.131,0xc9573d)
 w.prop('cup',.86,.448,.823,1,1.2,g)
 for(let i=0;i<2;i++){
  c(.61,.47,.85+i*.105,.042,.055,ink)
  c(.61,.499,.85+i*.105,.046,.011,metal)
 }
 // Clock leads, glasses, nested boxes, a worn photograph and spare key.
 for(let k=0;k<3;k++){
  const x=-5.42+k*.38
  b(x,.208,1.422,.36,.39,.49,canvas);b(x,.421,1.422,.378,.055,.504,leather)
  b(x,.29,1.168,.135,.061,.01,cream)
 }
 w.obstacle(-5.04,1.42,1.145,.49)
 for(let x of [-4.41,-4.303])w.mesh(new T.TorusGeometry(.046,.005,5,18),brass,x,.772,-1.16,g).rotation.x=PI*.5
 b(-4.356,.775,-1.16,.027,.008,.009,brass)
 for(let x of [-4.46,-4.254])b(x,.78,-1.24,.007,.007,.158,brass)
 b(-3.55,.857,-1.49,.28,.04,.18,wood)
 b(-3.55,1.03,-1.49,.237,.31,.04,dark)
 b(-3.55,1.03,-1.465,.20,.265,.018,cream)
 b(-3.55,1.05,-1.45,.174,.206,.014,0x416074)
 w.ball(-3.55,1.027,-1.44,.059,.046,.01,0xd6e0d8,g)
 // Kitchen rail with hanging utensils and a row of spice jars.
 c(4.926,1.47,.18,.019,1.68,metal).rotation.x=PI*.5
 for(let k=0;k<6;k++){
  const z=-.49+.20*k
  w.mesh(new T.TorusGeometry(.042,.007,5,12),brass,4.926,1.438,z,g)
  c(4.925,1.269,z,.012,.27,metal)
  w.ball(4.92,1.113,z,.015,.071,.045,k%2?wood:metal,g)
 }
 b(5.14,.45,1.54,.34,.91,1.02,wood);w.obstacle(5.14,1.54,.34,1.02)
 b(5.1,.936,1.54,.46,.065,1.075,cream)
 for(let i=0;i<7;i++){
  const z=1.15+.128*i
  c(5.07,1.051,z,.055,.17,colors[i%5])
  c(5.07,1.146,z,.056,.023,metal)
  b(5.012,1.056,z,.008,.059,.067,cream)
 }
 // Dirty glass and running rain share one small animated mask.
 const tex=paint(256,256,ctx=>{
  for(let k=0;k<53;k++){
   let x=(k*137)%256,y=k*91%256
   ctx.fillStyle='#cdefff57';ctx.fillRect(x,y,1,3+k%14)
   ctx.fillStyle='#f1ffff8e';ctx.fillRect(x,y+3+k%14,1.4,2)
  }
 })
 tex.wrapT=T.RepeatWrapping
 const drops=new T.MeshBasicMaterial({map:tex,transparent:true,depthWrite:false,opacity:.63})
 for(const [x,z,width] of [[-4.12,-1.673,1.51],[2.97,-2.242,1.68]]){
  const m=w.mesh(w.geom.plane,drops,x,1.59,z,g);m.scale.set(width,1.46,1)
  const pot=x+(x<0?1:-1)*width*.32
  c(pot,.965,z+.091,.088,.185,leather)
  c(pot,1.064,z+.091,.099,.04,cream)
  for(let i=0;i<7;i++){
   const leaf=w.ball(pot+.049*sin(i),1.17+.056*cos(i*3),z+.09+.04*cos(i),.028,.145,.023,burn?0x443531:0x416754,g)
   leaf.rotation.z=-.84*sin(i)
  }
 }
 w.perFrame.push((t,dt,cam,s)=>{if(s.fx)tex.offset.y=t*.19})
}
