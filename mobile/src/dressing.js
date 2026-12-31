import {PI,sin,cos} from './stage.js'

// All fixed dressing is folded into the room batches. Coordinates are in metres.
export function dress(w,g,burning,wood,dark,metal,brass){
 const b=(...args)=>w.box(...args,g),c=(...args)=>w.cyl(...args,g)
 const cord=0x222027,ivory=0xebdabe,ink=0x253943
 const cloth=w.mat(0xe5e3c9,'fabric'),scorch=burning?w.mat(0xcf9681,'char',2):dark
 const colors=[0xa04526,0x31536c,0xa1834b,0x34645a,0x56323b]
 function books(x,y,z,n){
  for(let i=0;i<n;i++){
   const h=.18+.09*Math.abs(sin(7*i)),a=x+.062*i
   if(burning&&x>0){
    const book=w.box(a,y+h/2,z,.057,h,.163,colors[i%5])
    w.perFrame.push((t,dt,cam,s)=>{
     const p=s.area==='ruins'?1:Math.min(1,Math.max(0,(s.fire-1.8-i*.13)*1.3))
     book.position.set(a+sin(i)*p*.23,(y+h/2)*(1-p*p)+.035*p*p,z+p*(1.35+.27*sin(i*2)))
     book.rotation.z=p*PI*.5;book.rotation.y=p*i
    })
    continue
   }
   b(a,y+h/2,z,.057,h,.163,colors[i%5])
   for(const dy of [.035,h-.036])b(a,y+dy,z+.083,.048,.01,.005,ivory)
  }
 }
 function outlet(x,z,y){
   b(x,y,z,.14,.148,.028,ivory)
   for(const a of [-.027,.027])b(x+a,y,z+.016,.013,.021,.008,ink)
 }
 // Minute hand points to the same missing minute in both rooms.
 function stopped(x,y,z,r){
  for(const [radius,d,m] of [[r,.045,dark],[r*.91,.062,ivory]])c(x,y,z,radius,d,m).rotation.x=PI/2
  for(let i=0;i<12;i++){
    const a=i*PI/6
    b(x+sin(a)*r*.75,y+cos(a)*r*.75,z+.035,.011,r*.14,.006,ink).rotation.z=-a
  }
  for(const a of [17*PI/30,2.28*PI/6]){
    const l=a>1.5?.71:.44
    b(x+sin(a)*l*r/2,y+cos(a)*l*r/2,z+.04,.016,r*l,.008,cord).rotation.z=-a
  }
 }
 stopped(-5.82,1.93,-1.68,.25)
 b(-5.12,1.56,-1.59,1.03,.046,.26,wood);books(-5.53,1.585,-1.58,8)
 for(let x of [-5.49,-4.74])b(x,1.48,-1.69,.045,.14,.064,brass)
 for(let x of [-6.42,-6.06]){
  b(x,1.25,1.107,.335,2.13,.036,dark)
  b(x+.1,1.12,1.07,.027,.23,.038,brass)
 }
 outlet(-4.01,-1.694,.39)
 w.line([[-4.63,.8,-1.39],[-4.26,.72,-1.42],[-4.19,.2,-1.35],[-4.01,.31,-1.61],[-4.01,.39,-1.66]],.012,cord,g)
 // Power strip beside the receiver, aerial wire and radiator feed.
 outlet(-.82,-2.295,.28)
 w.line([[-.82,.28,-2.27],[-.82,.24,-2.18],[-.79,.05,-2.04],[-.98,.035,-1.61],[-.99,.04,-.99],[-1.02,.21,-.84]],.017,cord,g)
 w.line([[.46,1.32,-2.24],[.36,1.74,-2.29],[.07,1.82,-2.29],[-.35,1.78,-2.29],[-.81,2.21,-2.29],[-.84,2.69,-2.29]],.012,cord,g)
 b(2.99,.24,-2.24,2.48,.055,.055,metal)
 c(1.88,1.33,-2.24,.041,2.66,metal)
 for(let i=0;i<4;i++)c(1.88,.25+i*.69,-2.24,.053,.05,brass)
 b(.75,2.11,-2.23,1.78,.056,.21,scorch)
 books(.053,2.14,-2.222,9)
 // Two reels, tuning window, feet and grille of a portable tape deck.
 b(1.13,2.305,-2.22,.58,.32,.175,ink)
 for(let a of [1.035,1.222]){
  c(a,2.32,-2.121,.079,.019,ivory).rotation.x=PI/2
  c(a,2.32,-2.106,.031,.015,cord).rotation.x=PI/2
 }
 b(1.13,2.19,-2.127,.38,.018,.014,w.lit(0xffac58))
 for(let k=0;k<5;k++)b(1.36,2.245+.034*k,-2.128,.052,.01,.014,metal)
 for(let i=0;i<4;i++){
   b(4.085,.13+i*.208,-.445,.041,.19,1,scorch)
   b(4.049,.17+i*.208,-.445,.073,.03,.25,brass)
 }
 // Kitchen cupboards, rail, pantry tins and a cloth folded over the handle.
 b(5.14,2.04,.05,.37,.86,2.18,wood)
 for(let i=0;i<4;i++){
   const z=-.75+i*.53
   b(4.934,2.04,z,.04,.795,.49,dark)
   b(4.897,1.8,z+.14,.047,.19,.032,brass)
 }
 b(5.17,1.16,.51,.29,.041,1.06,wood)
 for(let i=0;i<5;i++){
   c(5.13,1.31,.15+i*.18,.08,.25,colors[i])
   c(5.13,1.447,.15+i*.18,.084,.025,brass)
 }
 b(4.012,.544,-.44,.023,.37,.21,cloth)
 stopped(1.695,1.96,-2.274,.181)
 // Entry rack, breaker cabinet, twisted cable run and loose coat sleeves.
 b(1.973,1.95,6.38,.18,.06,1.35,wood)
 for(let i=0;i<3;i++){
   let z=5.93+i*.43
   b(1.985,1.77,z,.156,.05,.05,brass)
   b(1.992,1.295,z,.12,.9,.34,i===1?cloth:ink)
   for(let a of [-1,1])b(2.055,1.39,z+a*.148,.09,.64,.086,i===1?cloth:ink).rotation.x=-a*.126
 }
 b(4.064,1.69,2.99,.14,.69,.59,metal)
 b(3.98,1.69,2.99,.035,.47,.47,ink)
 for(let i=0;i<5;i++)b(3.95,1.65,2.82+i*.08,.04,.15,.045,i===4?0xbe441f:ivory)
 for(let i=0;i<3;i++){
   const z=2.91+i*.08
   w.line([[4.035,1.37,z],[4.05,.64,z],[4.041,.135,z],[4.018,.074,z+.41],[4.045,.074,3.92]],.016,cord,g)
 }
 b(4.015,.09,3.84,.109,.16,.32,ivory)
 // Bath shelf and plumbing. Leave the rim, mirror and taps unobstructed.
 b(5.37,1.36,3.762,1.68,.04,.176,wood)
 for(let i=0;i<5;i++){
   const x=4.74+i*.14,h=.13+.035*(i%3)
   c(x,1.38+h/2,3.767,.048,h,i%2?ivory:colors[i])
   c(x,1.39+h,3.767,.025,.044,brass)
 }
 for(let i=0;i<2;i++){
   c(6.412,1.382,3.77+i*.127,.041,2.764,metal)
   for(let j=0;j<4;j++)c(6.412,.25+j*.696,3.77+i*.127,.053,.043,brass)
 }
 b(5.26,1.64,5.817,1.18,.043,.065,metal)
 for(let i=0;i<2;i++)b(5.06+i*.44,1.31,5.781,.371,.69,.048,i?cloth:w.mat(0x41647b,'fabric'))
 for(let [x,z,a,d] of [[.62,-1.65,4,1.05],[4.4,-.49,1.72,2.3],[-5.58,.12,2.97,3.02],[5.2,4.28,3.62,1.67],[.31,1.45,3.31,1.26]])w.shadow(x,z,a,d,.026,g)
}
