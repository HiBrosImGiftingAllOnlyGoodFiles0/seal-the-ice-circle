import {clamp} from './stage.js'
const clips=GAME_AUDIO
let ctx,main,fx,bed,ready=false
const bank={},loops={}
export function unlock(settings){
 if(ctx){ctx.resume().catch(()=>{});return}
 if(!window.AudioContext)return
 ctx=new AudioContext()
 const comp=ctx.createDynamicsCompressor();comp.threshold.value=-17;comp.ratio.value=4;comp.connect(ctx.destination)
 main=ctx.createGain();main.connect(comp);fx=ctx.createGain();bed=ctx.createGain();fx.connect(main);bed.connect(main)
 main.gain.value=0
 ctx.resume().catch(()=>{})
 for(const [key,b64] of Object.entries(clips)){
  const bytes=atob(b64),buf=new ArrayBuffer(bytes.length),data=new Uint8Array(buf)
  for(let j=0;j<data.length;j++)data[j]=bytes.charCodeAt(j)
  ctx.decodeAudioData(buf).then(a=>{bank[key]=a;ready=true}).catch(()=>console.warn('Audio unavailable',key))
 }
}
function voice(name,gain,rate,loop,pan){
 if(!bank[name])return
 let source=ctx.createBufferSource(),amp=ctx.createGain(),p=ctx.createStereoPanner()
 source.buffer=bank[name];source.playbackRate.value=rate;source.loop=loop;source.connect(amp);amp.gain.value=gain
 amp.connect(p);p.pan.value=pan;p.connect(loop?bed:fx)
 return {source,amp,p}
}
export function sound(name,gain=.45,rate=1,offset=0,length,pan=0){
 const node=voice(name,gain,rate,false,pan);if(!node)return
 node.source.start(0,offset,length??Math.max(.01,bank[name].duration-offset))
}
let lastStep=-1
export function step(surface){
 const index=(lastStep+1+Math.floor(Math.random()*4))%5;lastStep=index
 
 sound('step'+(1+index%4),surface==='ice'?.32:.42,.88+Math.random()*.23,0,.39,(index%2?1:-1)*.12)
 if(surface==='ice')sound('ice_crack',.085,1.13+Math.random()*.4)
}
export function mix(state,cfg,paused,cam){
 if(!ctx||!ready)return
 let now=ctx.currentTime
 const gain=(param,x)=>{param.setTargetAtTime(x,now,.075)}
 gain(main.gain,paused||cfg.muted?0:cfg.volume/100)
 gain(bed.gain,cfg.ambient/100)
 const {id,area}=state
 let active={}
 if(area==='home'){
  active.wind=.085
  if(id==='clock')active.alarm=.39
  if(id==='pup')active.rustle=.55
  if(id==='mist'&&state.age<6.5)active.water=.53
  if(id==='portal')active.water=.46
 }
 if(area==='ice'||area==='yard'){const under=state.fall?.t>2.9
  active.wind=area==='ice'?(under?.07:.63+.22*Math.sin(now*.74)):.11
  active.sea=area==='ice'?(under?.2:.88):.28
  if(under)active.ear_ring=.066}
 if(area.startsWith('landing')||area==='cabin'||area==='dispatch')active.shaft=area==='cabin'?.42:.23
 if(['shore','crossing','echo','dawn'].includes(area)){active.sea=.37;active.wind=.12}
 if(area==='ruins'){active.wind=.13;active.fire_crackle=.09}
 if(area==='bedroom'||area==='lab'||area==='archive')active.wind=.085
 if(area==='fire'){active.fire_crackle=.25+.38*state.heat;active.blaze=.32*state.intensity;active.burn=.23+.34*state.intensity+.26*state.heat;if(state.fire<5)active.ear_ring=.11*clamp(1-state.fire/5)}
 for(let name of new Set([...Object.keys(active),...Object.keys(loops)])){
  let vol=active[name]||0,pan=0
  const pt={alarm:[-4.57,-1.24],rustle:[3.54,-.64],water:id==='portal'?[3,6.7]:[5.66,4.19]}[name]
  if(pt){let x=pt[0]-cam.position.x,z=pt[1]-cam.position.z,d=Math.max(.3,Math.hypot(x,z));pan=.7*(x*Math.cos(cam.rotation.y)-z*Math.sin(cam.rotation.y))/d;vol*=clamp(1.9/d)}
  if(!loops[name]&&vol){const n=voice(name,0,1,true,pan);if(n){n.source.start();loops[name]=n}}
  const n=loops[name];if(!n)continue
  gain(n.amp.gain,vol);gain(n.p.pan,pan)
  if(!vol&&n.amp.gain.value<.0005){n.source.stop();delete loops[name]}
 }
}
export function suspend(){ctx?.suspend().catch(()=>{})}
export function audioCheck(){return [ctx?.state,Object.keys(bank)]}
