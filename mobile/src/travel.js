import {margin,crossings} from './leads.js'
import {widthAt} from './fjord.js'
import {roomBounds} from './branches.js'
import {clamp} from './stage.js'
export const dist=(x,z,a,b)=>Math.hypot(x-a,z-b)
export function free(w,state,x,z,manual=false){
 if(state.area==='ice'){
  if(!manual&&(margin(x,z)<.1||z>7.4))return false
  if(!manual&&state.id==='route'&&z<2.47&&x<1.5)return false
 }else if(roomBounds[state.area]){
  const [minX,maxX,minZ,maxZ]=roomBounds[state.area]
  if(x<minX||x>maxX||z<minZ||z>maxZ)return false
 }else{
  if(x< -6.43||x>6.43||z>7.04||z< -2.24)return false
  if(x< -1.2&&Math.abs(z)>(x< -3?1.64:.43))return false
  if(z>2.41&&!(x>1.97&&x<4.03)&&!(z>3.75&&z<5.84&&x>-.43))return false
  if(!state.open&&Math.abs(x+3)<.27&&Math.abs(z)<.95)return false
 }
 for(let i=0;i<w.blocks.length;i++){
  const b=w.blocks[i]
  if(x>b[0]-.205&&x<b[1]+.205&&z>b[2]-.205&&z<b[3]+.205)return false
 }
 return true
}
export function near(state,x,z){
 const p=state.target;if(!p)return false
 if(state.area==='ice'){
   if(state.id==='part'&&state.age<1.1)return false
   if(state.id==='station'&&z<-3.45)return false
   if(['station','fuse','rotor','circle'].includes(state.id)&&state.age<1.25)return false
 }else if(!roomBounds[state.area]){
   if(p[0]>4.7&&p[2]>3.5&&(x<4.36||z<3.74))return false
   if(p[0]>-1&&x< -1.15)return false
   if(p[2]>6&&z<5.8)return false
 }
 return dist(x,z,p[0],p[2])<(roomBounds[state.area]?1.33:state.id==='clock'?1.95:state.id==='part'?1.33:1.68)
}
// A short walkable route also keeps the objective arrow from pointing into walls.
export function route(w,state,x,z){
 const p=state.target;if(!p||near(state,x,z))return []
 if(state.id==='circle')return crossings(x,z)
 const step=.21,W=140,origin=16870,start=[x,z,-1],queue=[start],seen=new Uint8Array(W*240);seen[origin]=1
 let best=0,score=1e6
 for(let i=0;i<queue.length;i++){
   const [a,b,par,k=origin]=queue[i],d=dist(a,b,p[0],p[2])
   if(d<score){best=i;score=d}
   if(d<1.17&&near({...state,age:9},a,b)){best=i;break}
   for(const [dx,dz] of [[0,-1],[-1,0],[1,0],[0,1],[-1,-1],[1,-1],[1,1],[-1,1]]){
     const key=k+dx+dz*W
     if(key<0||key>=seen.length||seen[key])continue
     const nx=a+dx*step,nz=b+dz*step
     if(!free(w,state,nx,nz)){seen[key]=1;continue}
     if(dx&&dz&&(!free(w,state,nx,b)||!free(w,state,a,nz)))continue
     seen[key]=1;queue.push([nx,nz,i,key])
   }
 }
 const chain=[]
 for(let i=best;i>0;i=queue[i][2])chain.unshift(queue[i])
 return chain
}
