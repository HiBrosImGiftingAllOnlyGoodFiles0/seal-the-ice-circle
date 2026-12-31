// The broken shoreline defines both visible faces and fall tests.
export const widthAt=z=>3.26+.34*Math.sin(z*1.7)+.32*Math.cos(z*2.43)+2.61*Math.min(1,Math.max(0,(-7-z)/3))
export const strips=[[-12,-10,-8,8],[-10,-9,-8,-.64],[-9,-8.5,-8,8],[-7.5,-6,-1.35,1.35],[-5,-4,-8,8],[-4,-2,.81,8],[-2,-1,-8,8],[0,9,-8,8]]
export const limits=(row,z)=>[Math.max(row[2],-widthAt(z)),Math.min(row[3],widthAt(z))]
export const rim=[[-0.95, -0.64], [-0.51, -0.89], [-0.36, -0.78], [-0.21, -0.98], [0.36, -1], [0.64, -0.81], [0.93, -0.84], [1, -0.41], [0.84, -0.29], [0.99, 0.17], [0.74, 0.78], [0.38, 0.69], [0.25, 0.93], [-0.26, 1], [-0.61, 0.79], [-0.78, 0.87], [-0.99, 0.3], [-0.79, 0.13], [-1, -0.09]].map(([x,z])=>[x*1.35,-6.75+.75*z])
function raftMargin(x,z){
 let inside=false,best=1e5
 for(let i=0;i<rim.length;i++){
   const [u,v]=rim[(i+rim.length-1)%rim.length],[X,Z]=rim[i],dx=X-u,dz=Z-v
   if((Z>z)!=(v>z)&&x<u+dx*(z-v)/dz)inside=!inside
   const t=Math.max(0,Math.min(1,((x-u)*dx+(z-v)*dz)/(dx*dx+dz*dz)))
   best=Math.min(best,Math.hypot(x-u-t*dx,z-v-t*dz))
 }
 return inside?best:-best
}
export function fracture(x){
 const k=Math.floor(x*4),f=x*4-k
 const shift=i=>.081*Math.sin(.92*i)+.052*Math.sin(2.15*i)
 return (1-f)*shift(k)+f*shift(k+1)
}
export function margin(x,z){
 const raw=z
 z-=fracture(x)
 const a=Math.floor(2*z)*.5,f=2*(z-a)
 const w=widthAt(a)*(1-f)+widthAt(a+.5)*f
 let best=-Infinity
 for(let i=0;i<strips.length;i++){
   const [u,v,l,r]=strips[i]
   if(u===-7.5){if(z>-9&&z<-4.5)best=Math.max(best,raftMargin(x,raw));continue}
   best=Math.max(best,Math.min(z-u,v-z,x-l,r-x))
   if(i&&strips[i-1][1]===u){
     const [prev,,ll,rr]=strips[i-1]
     best=Math.max(best,Math.min(z-prev,v-z,x-Math.max(l,ll),Math.min(r,rr)-x))
   }
 }
 return Math.min(best,w-Math.abs(x))
}
export const onRaft=(x,z)=>z>=-7.5&&z<=-6&&raftMargin(x,z)>0
export const heave=t=>-.068+.044*Math.sin(t*1.77)
// A jump link carries a landing point. Turn before takeoff, never steer in midair.
export function crossings(x,z){
 const a=[]
 if(z>0){
   if(z>1.02)a.push([.1,1.02])
   a.push([.1,.48,[.1,-1.48]])
 }
 if(z>-2)a.push([1.61,-1.5])
 if(z>-4.38)a.push([1.61,-4.38])
 if(z>-5)a.push([.01,-4.52,[.01,-6.42]])
 if(z>-7.5)a.push([-.21,-7.03,[-1.31,-8.8]])
 if(z>-9)a.push([-1.37,-8.78])
 if(z>-10.42)a.push([-1.37,-10.42])
 a.push([0,-11.31])
 return a
}
export function hint(z){
 if(z>0)return 'Прыжок у кромки|Jump at the edge'
 if(z>-4)return 'Обойди разлом справа|Go around on the right'
 if(z>-5)return 'Прыгай на льдину посередине|Jump to the floe in the middle'
 if(z>-7.5)return 'Прыгни с края льдины чуть левее|Jump slightly left from the far edge'
 return 'Обойди слева и позови тюленей|Go left and call the seals'
}
