import {hint as iceHint,onRaft,heave} from './leads.js'
import {dive,margin,loseFooting} from './storm.js'
import * as T from 'three'
import {automatic,configure} from './detail.js'
import {Stage,clamp,v,sin,cos,PI} from './stage.js'
import {title,ice} from './north.js'
import {home} from './home.js'
import {yard} from './yard.js'
import {unlock,mix,sound,step,suspend,audioCheck} from './audio.js'
import {stages,chapters,originalNote} from './story.js'
import {near,free,dist,route} from './travel.js'
import {endingNames,endingLines,isFixed,indoorHome,buoyLane,waitBefore} from './branches.js'
import {decorateHome,epilogueScene} from './epilogue-world.js'

const $=id=>document.getElementById(id),layer=$('layer'),hud=$('hud')
const mobile=matchMedia('(pointer: coarse)').matches||navigator.maxTouchPoints>0||navigator.userAgent.includes('SealAndroid')
document.body.classList.toggle('mobile',mobile)
const read=k=>{try{return JSON.parse(localStorage.getItem('seal90.mobile.'+k))}catch{return null}}
const write=(k,v)=>{try{localStorage.setItem('seal90.mobile.'+k,JSON.stringify(v));return true}catch{return false}}
function safeLegacySettings(){
 try{return JSON.parse(localStorage.getItem('seal5.settings'))||{}}catch{return {}}
}
const cfg={lang:0,bright:100,fov:63,volume:70,ambient:75,sense:95,steps:false,fx:true,hints:true,quality:0,textures:0,fps:60,stats:false,muted:false,...(read('settings')||safeLegacySettings())}
let autoScale=1,slowFrames=0,fastFrames=0
for(const key of ['quality','textures'])if(![0,1,2,3].includes(cfg[key]))cfg[key]=0
const quality=()=>cfg.quality||autoLevel
if(!Number.isFinite(cfg.fov)||cfg.fov<50||cfg.fov>95)cfg.fov=63
const caps=[60,120,144,165]
if(!caps.includes(cfg.fps))cfg.fps=60
const isAndroid=navigator.userAgent.includes('SealAndroid')
const L=s=>typeof s==='string'?s.split('|')[cfg.lang]??s.split('|')[0]:s
const pref=()=>write('settings',cfg)
const renderer=new T.WebGLRenderer({canvas:$('gl'),antialias:!mobile,powerPreference:'high-performance',alpha:false})
const autoLevel=automatic(renderer)
const scene=new T.Scene(),cam=new T.PerspectiveCamera(63,1,.045,210)
cam.rotation.order='YXZ'
const state={id:'',area:'',age:0,fire:0,boom:-1,fx:true,open:false,sound,jolt:0}
let world=null,mode='menu',idx=0,elapsed=0,choice=0,timer=0,saved=read('progress')
if(!saved||!stages[saved.idx])saved=null
let time=0,yaw=0,pitch=0,moveTime=0,bob=0,tip=0,auto=false,path=[],navTimer=0,knocked=false,nextStep=0,canAct=false
const keys=new Set(),stick={x:0,z:0,id:null},look={id:null},pc={x:0,z:0}
const stage=()=>stages[idx]
const checkpoint=(id,slot=null)=>enter(stages.findIndex(s=>s.id===id),slot)
const endings=new Set(Array.isArray(read('endings'))?read('endings'):[])
let boatLane=0,boatPosition=0, focusMark=2
const locations={bedroom:[0,0],landing01:[0,2.4],landing02:[-2.25,2.4],landing07:[-2.25,2.4],
 cabin:[0,.85],dispatch:[0,2.46],lab:[0,2.46],archive:[1.22,-.57]}
const caption=(s)=>'<p>'+L(s)+'</p>'
const waitTime=()=>waitBefore[state.id]??(state.area==='yard'?8.6:.15)
const canInteract=()=>!state.jump&&state.age>=waitTime()&&(state.target?near(state,pc.x,pc.z):true)

const where=()=>String(stage().ch+1).padStart(2,'0')+'  /  '+L(chapters[stage().ch])
function resize(){
 const w=innerWidth,h=innerHeight
 const ratio=Math.min(devicePixelRatio,([0,760,1080,mobile?1440:2020][quality()])/Math.max(w,h),mobile?1.75:2)
 renderer.setPixelRatio(ratio*(cfg.quality?1:autoScale))
 renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix()
}
// Scale only the 3D buffer, leaving touches and HUD at native resolution.
// Ignore transition frames and keep manual presets fixed.
function adapt(ms){
 if(cfg.quality||mode!=='game'||state.age<1.5){slowFrames=fastFrames=0;return}
 slowFrames=ms>36?slowFrames+1:0
 fastFrames=ms<19?fastFrames+1:0
 const scale=slowFrames>=2?Math.max(.62,autoScale*.8):fastFrames>=8?Math.min(1,autoScale+.08):autoScale
 if(scale!==autoScale){autoScale=scale;slowFrames=fastFrames=0;resize()}
}
function light(){
 state.fx=cfg.fx;state.bright=cfg.bright/100
 $('gl').style.filter=cfg.bright===110?'none':'brightness('+cfg.bright/110+')'
 $('lens').style.opacity=cfg.fx?'1':'0'
}
function change(area){
 blink(0)
 if(world)world.dispose()
 $('heat').hidden=area!=='fire'
 $('heatShade').hidden=area!=='fire'
 world=new Stage(scene);world.level=quality();world.textureSize=256<<((cfg.textures||(mobile?Math.min(quality(),2):quality()))-1);state.area=area;cam.fov=isFixed(area)?63:cfg.fov;cam.updateProjectionMatrix()
 if(area==='menu')title(world)
 if(area==='home'||area==='fire')home(world,area==='fire')
 if(area==='ice')ice(world)
 if(area==='yard')yard(world)
 if(area==='ruins'||area==='archive'){home(world,false,area==="ruins");decorateHome(world,area)}
 if(!['menu','home','fire','ice','yard','ruins','archive'].includes(area))epilogueScene(world,area)
 configure(world,quality(),area,renderer)
 const stageWorld=world
 stageWorld.ready=false
 stageWorld.materialsReady=Promise.all(stageWorld.materialJobs).then(()=>{
  if(world!==stageWorld||stageWorld.disposed)return
  stageWorld.ready=true
  if(stageWorld.shadowLight)stageWorld.shadowLight.shadow.needsUpdate=true
  if(mode!=='game'&&mode!=='menu')world.ready&&renderer.render(scene,cam)
 })
}
function resetInput(){
 keys.clear();stick.x=stick.z=0;stick.id=look.id=null
 $('stick').firstElementChild.style.transform=''
 auto=false;path=[];navTimer=0
}
function overlay(kind,html='',style=''){
 const refresh=mode===kind&&(kind==='settings'||kind==='task')
 mode=kind;layer.className=style;layer.innerHTML=html;hud.hidden=kind!=='game'
 if(refresh&&layer.firstElementChild)layer.firstElementChild.style.animation='none'
 resetInput()
}
const button=(id,text,primary=false)=>'<button id="'+id+'" class="'+(primary?'primary':'')+'">'+L(text)+'</button>'
const click=(id,fn)=>{if($(id))$(id).onclick=fn}
const icons={
 sound:'<path d="M4 9H8L13 5V19L8 15H4ZM16 9Q19 12 16 15M19 6Q25 12 19 18"/>',
 mute:'<path d="M4 9H8L13 5V19L8 15H4ZM16 9L22 15M16 15L22 9"/>',
 full:'<path d="M4 9V4H9M15 4H20V9M20 15V20H15M9 20H4V15"/>'
}
function svg(name){return '<svg viewBox="0 0 24 24">'+icons[name]+'</svg>'}
function menu(){
 state.id='menu';change('menu')
 const more=saved&&!saved.done
 overlay('menu','<main class="start"><div class="eyebrow">SEAL &nbsp; / &nbsp; THE ICE CIRCLE</div><h1>'+L('Тюлень|Seal')+'</h1><div class="subtitle">'+L('Ледяной круг|The ice circle')+'</div><div class="mainBtns">'+
 (more?button('resume',L('Продолжить|Continue')+' <b>↗</b>',true):'')+button('new',L('Новая игра|New game')+' <b>→</b>',!more)+button('settings',L('Настройки|Settings')+' <b>☼</b>')+(endings.size?button('routeList','Концовки|Endings'):'')+'</div></main><div class="top"><button class="round" id="mute" aria-label="'+L('Звук|Sound')+'">'+svg(cfg.muted?'mute':'sound')+'</button>'+
 (!navigator.userAgent.includes('SealAndroid')&&document.fullscreenEnabled?'<button class="round" id="fullscreen" aria-label="Fullscreen">'+svg('full')+'</button>':'')+'</div><div class="version">BETA &nbsp; 0.9.1 · '+(isAndroid?'ANDROID EMBER':'PC / WEB')+' &nbsp; · &nbsp; '+L('ПОЛЯРНАЯ НОЧЬ|POLAR NIGHT')+'</div>','title')
 click('new',()=>{unlock(cfg);if(more)confirmNew();else start()})
 click('resume',()=>{unlock(cfg);start(saved)})
 click('routeList',()=>showEndings())
 click('settings',()=>settings(false));click('mute',()=>{toggleMute();$('mute').innerHTML=svg(cfg.muted?'mute':'sound')})
 click('fullscreen',()=>{if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen().catch(()=>{})})
}
function toggleMute(){cfg.muted=!cfg.muted;pref();unlock(cfg)}
function card(kind,head,body,footer,back,eyebrow=where(),style=''){
 overlay(kind,'<section class="card"><header><div><div class="tag">'+eyebrow+'</div><h2>'+L(head)+'</h2></div>'+(back?'<button aria-label="'+L('Назад|Back')+'" id="back" class="round">×</button>':'')+'</header>'+body+(footer?'<footer>'+footer+'</footer>':'')+'</section>',style)
 click('back',back)
}
function confirmNew(){
 card('confirm','Начать сначала?|Start over?','<p>'+L('Текущая контрольная точка будет заменена.|Your current checkpoint will be replaced.')+'</p>',button('no','Отмена|Cancel')+button('yes','Начать|Start',true),menu,'SEAL')
 click('no',menu);click('yes',()=>start())
}
function settings(inGame){
 let ranges=[['fov','Угол обзора|Field of view',50,95],['bright','Яркость|Brightness',70,160],['sense','Чувствительность|Sensitivity',45,180],['volume','Общий звук|Master volume',0,100],['ambient','Окружение|Ambience',0,100]]
 let opts=[['steps','Звук шагов|Footsteps'],['fx','Эффекты|Effects'],['hints','Указатель|Guide'],['quality','Графика|Quality'],['textures','Текстуры|Textures'],['fps','Лимит FPS|FPS cap'],['stats','Счётчик кадров|Frame counter'],['lang','Язык|Language']]
 const preset=['Авто|Auto','Низкое|Low','Среднее|Medium','Высокое|High']
 const back=()=>inGame?pause():menu()
 card('settings','Настройки|Settings','<div class="settings">'+ranges.map(([id,name,min,max])=>'<label><output id="'+id+'V">'+cfg[id]+(id==='fov'?'°':'%')+'</output>'+L(name)+'<input id="'+id+'" type="range" min="'+min+'" max="'+max+'" value="'+cfg[id]+'"></label>').join('')+opts.map(([id,name])=>button(id,L(name)+' · '+(id==='fps'?cfg.fps:['quality','textures'].includes(id)?L(preset[cfg[id]])+(cfg[id]===0?' ('+L(preset[id==='textures'&&mobile?Math.min(quality(),2):quality()]).toLowerCase()+')':''):id==='lang'?(cfg.lang?'English':'Русский'):cfg[id]?L('Вкл|On'):L('Выкл|Off')))).join('')+'</div><p class="small">'+L('Эффекты управляют вспышками, частицами и покачиванием камеры.|Effects control flashes, particles and head movement.')+'</p>',button('apply','Готово|Done',true),back,'SEAL   /   0.9.1 BETA EMBER')
 for(let [id] of ranges)$(id).oninput=e=>{cfg[id]=+e.target.value;$(id+'V').textContent=cfg[id]+(id==='fov'?'°':'%');if(id==='fov'&&inGame&&!isFixed(state.area)){cam.fov=cfg.fov;cam.updateProjectionMatrix();world.ready&&renderer.render(scene,cam)}if(id==='volume')cfg.muted=false;light();pref()}
 for(let [id] of opts)click(id,()=>{const scroll=layer.firstElementChild.scrollTop
   if(id==='fps')cfg.fps=caps[(caps.indexOf(cfg.fps)+1)%caps.length]
   else if(id==='quality'||id==='textures')cfg[id]=(cfg[id]+1)%4
   else if(id==='lang')cfg.lang=1-cfg.lang
   else cfg[id]=!cfg[id]
   pref();light()
   if(id==='quality'||id==='textures'){
     resize();change(state.area);world.pixels=renderer.domElement.height
     for(const f of world.perFrame)f(time,0,cam,state)
     world.ready&&renderer.render(scene,cam)
   }
   settings(inGame)
   layer.firstElementChild.scrollTop=scroll})
 click('apply',back)
}
function pause(){
 if(state.fall)recover()
 if(state.area==='menu')return
 save()
 card('pause','Пауза|Paused','<p>'+L(stage().goal)+'</p><div class="grid">'+button('resume','Продолжить|Resume',true)+button('settings','Настройки|Settings')+button('read','Дневник|Journal')+button('home','В меню|Main menu')+'</div>',play)
 click('resume',play);click('settings',()=>settings(true));click('read',()=>journal(true));click('home',menu)
}
function journal(paused=false){
 if(state.fall)return
 const back=paused?pause:play
 const entries=stages.slice(0,idx).filter(st=>st.task==='note'||(['mail02','mail07','logBook'].includes(st.id)&&stage().ch>=8)).reverse()
 card('journal','Дневник|Journal','<p>'+L(stage().goal)+'</p><p class="small">'+L(mobile?'Левый стик — ходьба. Проведи справа для обзора. Нажми на задание, чтобы идти к цели.|Use the left stick to move. Swipe right side to look. Tap the objective to walk there.':'WASD — ходьба, зажми мышь для обзора, E — действие, Q — идти к цели, Esc — пауза.|WASD to move, drag to look, E to interact, Q to walk to the goal, Esc to pause.')+'</p><div class="grid">'+entries.map(s=>button('j'+s.id,s.id==='mail02'?'217 / 02':s.id==='mail07'?'217 / 07':s.id==='logBook'?'Журнал смены|Shift log':originalNote[0])).join('')+'</div>',button('ok','Назад|Back',true),back)
 click('ok',back)
 for(let s of entries)click('j'+s.id,()=>{const [head,text]=s.text?[s.goal,s.text]:originalNote;card('entry',head,'<p>'+L(text)+'</p>',button('ok','Назад|Back'),()=>journal(paused));click('ok',()=>journal(paused))})
}
function save(done=false){
 if(state.fall||state.jump)return
 const unsafe=state.area==='ice'&&margin(pc.x,pc.z)<.9
 if(unsafe&&saved?.idx===idx)return
 if(state.area==='menu')return
 saved={idx,repeat:!!state.repeat,choice,done,lane:boatLane,boatPosition,focus:focusMark,health:state.health,x:unsafe?0:pc.x,z:unsafe?(state.id==='circle'?2.62:5.77):pc.z,yaw,pitch,elapsed,age:Math.min(10,state.age),fire:state.fire,boom:state.boom,arcAge:state.arcAge}
 if(write('progress',saved)){
  $('saving').animate([{opacity:0,transform:'rotate(-25deg)'},{opacity:1,offset:.12},{opacity:1,offset:.78},{opacity:0,transform:'rotate(335deg)'}],{duration:1550})
 }else say('Сохранения недоступны|Storage unavailable',4)
}
function play(){
 unlock(cfg);overlay('game');updateHud();navTimer=0
}
function say(s,sec=4){$('notice').textContent=L(s);tip=sec}
function flash(){
 if(!cfg.fx)return
 $('fade').style.transition='none';$('fade').style.opacity='.86'
 requestAnimationFrame(()=>requestAnimationFrame(()=>{$('fade').style.transition='opacity .69s';$('fade').style.opacity='0'}))
}
function start(slot){
 for(const key of Object.keys(progress))delete progress[key]
 choice=slot?.choice??0;elapsed=slot?.elapsed||0;knocked=false
 boatLane=slot?.lane??0;boatPosition=slot?.boatPosition??0;focusMark=slot?.focus??2
 enter(slot?.idx??0,slot,true)
}
function enter(i,slot=null,restart=false){
 state.jump=null
 const previous=state.id
 idx=i;const st=stage()
 state.repeat=st.area==='fire'&&(slot?!!slot.repeat:previous==='sleepFire'||!!state.repeat)

 state.cameraTarget=null;state.laneVisual=boatPosition
 Object.assign(state,{id:st.id,target:st.pos,age:slot?.age||0,open:st.area==='fire'?st.id==='escape':indoorHome(st.area)&&i>1,jolt:0})
 if(st.area!==state.area||restart){
   change(st.area)
   pc.x=st.area==='ice'?0:-4.0;pc.z=st.area==='ice'?6.12:.37
   yaw=st.area==='ice'?0:.14;pitch=st.area==='ice'?-.31:-.22;moveTime=bob=0
   state.health=slot?.health??100;state.heat=0;state.intensity=0;state.cough=0
   state.fire=slot?.fire||0;state.boom=slot?.boom??-1;state.arcAge=slot?.arcAge??-1;state.knockback=null;blink(0)
   if(locations[st.area]){[pc.x,pc.z]=locations[st.area];yaw=0;pitch=0}
   if(st.area==='archive'){yaw=-1.18;pitch=-.31}
   if(st.id==='morningAlarm'||st.id==='ashDrawer'){pc.x=-4;pc.z=.37;yaw=.12;pitch=-.22}
   if(st.area==='fire'){yaw=-1.19;pitch=-.13;sound('ear_ring',.075)}
   if(st.area==='yard')sound('rustle',.36,.77)
   if(slot){
     if(slot.arcAge>=0&&slot.arcAge<1.56&&st.area==='fire')state.knockback={x:slot.x,z:slot.z}
    pc.x=slot.x;pc.z=slot.z;yaw=slot.yaw;pitch=slot.pitch
    // Migrate checkpoints saved before the new cabinets and shelf edges.
    if(!isFixed(st.area)&&!free(world,state,pc.x,pc.z)){
     outer:for(let r=.08;r<5;r+=.08)for(let j=0;j<40;j++){
      const x=slot.x+r*cos(j*PI/20),z=slot.z+r*sin(j*PI/20)
      if(free(world,state,x,z)){pc.x=x;pc.z=z;break outer}
     }
    }
   }
   if(!restart)flash()
 }
 tip=0;$('notice').textContent='';$('tutorial').textContent=''
 play()
 if(st.id==='morningAlarm'&&!slot)sound('alarm',.3)
 if(!slot){
  const cue={chain:'latch',land:'floe',route:'echo0',circle:'echo1',memoryKey:'drop_key',stairs01:'latch',liftCode:'lift_door',liftZero:'lift_run',radioCheck:'echo2',logBook:'tape',reply:'echo3',negative:'tape',callHome:'echo4',fifthPhoto:'latch',ashDrawer:'impact',ruby:'echo0',paperFall:'echo4',relayRight:'echo2',relayCenter:'echo3'}
  if(cue[st.id])sound(cue[st.id],.39)
 }
 if(st.id==='memorySeal'&&!slot)flash()
 if(st.id==='focus'&&!slot)focusMark=2
 if(st.id==='relayLeft'&&!slot){boatLane=0;boatPosition=0}
 if(!slot){
   const cues={
    clock:'Опять 02:17. Часы не идут.|02:17 again. The clock has stopped.',
    door:'Под дверью пахнет морем.|The smell of the sea comes under the door.',
    letter:'В гостиной что-то блеснуло.|Something glinted in the living room.',
    window:'Три удара. Потом звук за спиной.|Three knocks. Then a sound behind you.',
    bath:'Он дрожит. Ему нужна вода.|He’s shivering. He needs water.',
    mist:'Вода прибывает. На зеркале проступают цифры.|Water rises. Numbers appear on the mirror.',
    chain:'На замке четыре кольца. Вспомни будильник.|Four rings. Remember the alarm.',
    land:'Снег солёный. Мы здесь уже были.|The snow tastes of salt. We’ve been here before.',
    trail:'Лёд треснул. Искра показывает обход.|The ice cracked. Spark knows the way.',
    rotor:'Ток есть. Нужно поймать ветер.|Power is back. Catch the wind.',
    circle:'Шесть теней движутся подо льдом.|Six shadows move under the ice.',
    wake:'02:18. Дым в спальне. Надо наружу!|02:18. Smoke in the bedroom. Get out!',
    stars:'Трава. Холодная и мокрая. Я дома.|Grass. Cold and wet. I’m home.'
   }
   if(cues[st.id])say(cues[st.id])
   if(st.id==='letter')sound('rustle',.24,.85,.19,.74,-.35)
   if(st.id==='window')sound('wind',.37,.78,0,1.61,.44)
   if(st.id==='circle')sound('sea',.39,.8,.4,2.44,-.57)
   if(st.id==='trail')sound('ice_crack',.52)
   if(st.id==='pup')for(let k=0;k<3;k++)setTimeout(()=>{if(state.id==='pup')sound('door',.58,.84,.12,.31)},k*340)
   if(st.id==='portal')sound('water',.36,.78)
 }
 save()
}
function next(){
 const id=state.id
 if(id==='door'||id==='wake')sound('door',.9,id==='wake'?.8:1)
 if(['pet','pup','bath','part'].includes(id))sound('rustle',.32)
 if(['fuse','chain','rotor'].includes(id))sound('door',.6,1.18,0,.48)
 if(id==='escape'&&state.repeat)return checkpoint('ashDrawer')
 enter(idx+1)
}
function updateHud(){
 const group=stages.filter(st=>st.ch===stage().ch)
 const seq=group.indexOf(stage())
 $('routeInfo').textContent=L('Финалы|Endings')+'  '+endings.size+' / 7'
 $('phaseLine').hidden=stage().ch>=6
 $('phaseLine').style.setProperty('--percent',((seq+1)*100/group.length)+'%')
 $('hud').classList.toggle('danger',state.area==='fire')

 $('chapter').textContent=state.repeat?L('V   /   Снова 8:88|V   /   8:88 again'):where();$('goal').textContent=L(stage().goal)
 $('jump').hidden=state.area!=='ice'
 $('jump').textContent=L('↑ Прыжок|↑ Jump')
 $('act').textContent=(mobile?'':'E   ')+L(stage().action)
 $('act').hidden=true;$('marker').hidden=true
 $('stick').style.visibility=isFixed(state.area)?'hidden':'visible'
 $('cross').hidden=isFixed(state.area)
 $('book').hidden=state.area==='crossing'
 $('boatControls').hidden=state.area!=='crossing'

}
function showEndings(){
 const clues=['Посмотри за окно','Оставь телефон на зарядке в игре','Отпусти тюленя','Ответь на сигнал у берега','Дождись конца поездки','Ответь по рации','Прояви пятый кадр']
 const hints=['Look out the window','Leave the in-game phone charging','Let the seal go','Answer the signal by the shore','Wait until the lift stops','Answer the radio','Develop the fifth print']
 const unlocked='<div class="routes">'+Object.entries(endingNames).map(([id,name],i)=>'<div class="'+(endings.has(id)?'found':'')+'"><b>0'+(i+1)+'</b> '+(endings.has(id)?L(name):L('Скрыто|Hidden'))+'<small>'+(endings.has(id)?L(endingLines[id]):cfg.hints?(cfg.lang?hints:clues)[i]:'···')+'</small></div>').join('')+'</div>'
 card('endingList','Концовки|Endings',unlocked,button('again','Ко второй ночи|Second Night',true),menu,endings.size+' / 7')
 click('again',()=>checkpoint('phone'))
}
function finish(id){
 endings.add(id);write('endings',[...endings]);save(true)
 card('end',endingNames[id],caption(endingLines[id]),button('again','Ко второй ночи|Second Night',true)+button('endmenu','В меню|Main menu'),menu,endings.size+' / 7','end')
 click('again',()=>checkpoint('phone'))
 click('endmenu',menu)
}
function follow(link){
 if(link.startsWith('@'))finish(link.slice(1))
 else checkpoint(link)
}
function branch(){
 const s=stage()
 if(s.id==='liftCode'){
  let code=''
  const body='<p id="code" aria-live="polite">···</p><div class="grid keypad">'+[1,2,3,4,5,6,7,8,9,0].map(d=>button('digit'+d,String(d))).join('')+button('clear','Стереть|Clear')+'</div>'
  card('task','Клавиатура лифта|Lift keypad',body,'',play)
  for(let d=0;d<=9;d++)click('digit'+d,()=>{
   code+=d
   $('code').textContent=code.padEnd(3,'·')
   if(code==='019'){sound('door',.68);follow('liftZero')}
   else if(code.length===3){code='';$('code').textContent=L('Код не принят|Wrong code')}
  })
  click('clear',()=>{code='';$('code').textContent='···'})
  return
 }
 if(s.id==='focus'){
  const show=()=>{
   card('task','Фотоувеличитель|Enlarger',caption('На кольце царапина у четвёртой отметки.|A scratch marks the fourth notch.')+'<p id="mark">'+focusMark+' / 5</p>',button('previous','←')+button('nextmark','→')+button('ok','Зафиксировать|Lock focus',true),play)
   $('ok').disabled=focusMark!==4
   click('previous',()=>{focusMark=focusMark===1?5:focusMark-1;show()})
   click('nextmark',()=>{focusMark=focusMark===5?1:focusMark+1;show()})
   click('ok',()=>follow('develop'))
  }
  show();return
 }
 if(s.id in buoyLane){
  if(!canInteract())return
  if(state.age<1.7||Math.abs(boatPosition-buoyLane[s.id])>=.26)return
  sound('tv_burst',.22)
  follow(s.links[0][1]);return
 }
 if(s.links.length===1&&!s.text){
  sound(s.id==='develop'?'water':'rustle',.38)
  follow(s.links[0][1]);return
 }
 const choices=s.links.map(([label],i)=>button('branch'+i,label,i===0)).join('')
 card('task',s.goal,s.text?caption(s.text):'',choices,play)
 s.links.forEach(([,id],i)=>click('branch'+i,()=>follow(id)))
}
function act(){
 if(state.fall||state.knockback)return
 if(mode!=='game')return
 if(state.area==='yard'){if(canInteract())checkpoint('phone');return}
 if(!canInteract())return
 if(stage().links){branch();return}
 if(!near(state,pc.x,pc.z))return
 if(stage().task)task(stage().task);else next()
}
const progress={}
function task(key){
 const back=play
 const labels={
   radio:'Голос между каналами|A voice between channels', valves:'Три трубы|Three pipes',
   mirror:'Зеркало помнит|The mirror remembers', chain:'Четыре кольца|Four rings',
   grid:'Подо льдом|Under the ice', witnesses:'Шесть свидетелей|Six witnesses'
 }
 if(key==='note'){
   card('task',originalNote[0],'<p>'+L(originalNote[1])+'</p>',button('ok','Забрать письмо|Take letter',true),back)
   click('ok',next);return
 }
 const p=progress[key]??={round:0,dial:0,values:key==='valves'?[0,0,0]:[0,0,0,0],marks:key==='grid'?[30]:[],message:''}
 const target=[4,8][p.round]
 const tracks=[30,24,25,26,20,14,13,7,8,9,10,16,17,11,5]
 const options={mirror:['Луна|Moon','Дверь|Door','Глаз|Eye','Волна|Wave'],witnesses:['Луна|Moon','Глаз|Eye','Волна|Wave','Рука|Hand','Дверь|Door','Тюлень|Seal']}[key]
 const pattern=key==='mirror'?[0,2,1]:[0,3,4,2,1,5]
 const cue={
   radio:L('Настрой частоту |Tune to ')+(64+2*target)+'.0 MHz · '+(p.round+1)+'/2',
   valves:L('Давление должно быть 5 / 7 / 5. Схема 2A+B, B+2C, A+C.|Set pressure to 5 / 7 / 5. Diagram: 2A+B, B+2C, A+C.'),
   chain:L('Замок показывает часы и минуты. Вспомни будильник.|The lock reads hours and minutes. Remember the alarm.'),
   grid:L('Веди линию от старта к выходу по соседним целым льдинам.|Connect intact tiles from start to exit.'),
 }[key]??pattern.map(i=>L(options[i])).join(' → ')
 let body=''
 if(key==='radio')body='<div class="picks">'+button('minus','−')+'<span class="code">'+(64+p.dial*2)+'.0 MHz</span>'+button('plus','+')+'</div>'
 if(key==='valves'||key==='chain'){
   const [a,b,c]=p.values
   body='<div class="code">'+(key==='valves'?[2*a+b,b+2*c,a+c].join(' / '):p.values.slice(0,2).join('')+':'+p.values.slice(2).join(''))+'</div><div class="picks">'+p.values.map((n,i)=>button('k'+i,(key==='valves'?String.fromCharCode(65+i)+' ':'')+n)).join('')+'</div>'
 }
 if(options)body='<div class="picks">'+options.map((x,i)=>button('k'+i,x,p.marks.includes(i))).join('')+'</div>'
 if(key==='grid')body='<div class="iceGrid">'+Array.from({length:36},(_,i)=>button('k'+i,i===30?'▶':i===5?'★':tracks.includes(i)?'◇':'×',p.marks.includes(i))).join('')+'</div>'
 card('task',labels[key],'<p>'+cue+'</p>'+body+'<div class="small">'+L(p.message)+'</div>',key==='grid'?button('reset','Сбросить|Reset'):options?'':button('ok',key==='radio'?'Слушать|Listen':'Открыть|Open',true),back)
 const draw=()=>{
   if(key==='radio')sound('burn',.12,1.82,.81,.14)
   if(key==='chain'||key==='valves')sound('door',.23,key==='chain'?2.08:1.27,.21,.13)
   if(key==='grid'||key==='witnesses')sound('ice_crack',.14,1.1+.08*p.marks.length,0,.21)
   if(key==='mirror')sound('water',.25,1.57,.31,.29)
   task(key)
 }
 const finish=()=>{sound('door',.24,1.59,.11,.41);delete progress[key];next()}
 if(key==='radio'){
   click('minus',()=>{p.dial=(p.dial+19)%20;draw()});click('plus',()=>{p.dial=(p.dial+1)%20;draw()})
   click('ok',()=>{if(p.dial!==target){p.message='Слышны только помехи.|Only static.';draw()}else if(p.round===0){p.round=1;p.dial=7;p.message='Не верь отражению.|Do not trust the reflection.';draw()}else finish()})
 }
 if(key==='valves'||key==='chain'){
   p.values.forEach((_,i)=>click('k'+i,()=>{p.values[i]=(p.values[i]+1)%(key==='valves'?5:10);draw()}))
   click('ok',()=>{if(p.values.join('')===(key==='valves'?'213':'0217'))finish();else{p.message='Проверь значения.|Check the values.';draw()}})
 }
 if(options)options.forEach((_,i)=>click('k'+i,()=>{
   if(i===pattern[p.marks.length])p.marks.push(i)
   else p.message='Сверь порядок с подсказкой.|Check the sequence.'
   if(p.marks.length===pattern.length)finish();else draw()
 }))
 if(key==='grid'){
   click('reset',()=>{p.marks=[30];draw()})
   for(let i=0;i<36;i++)click('k'+i,()=>{
     const k=p.marks[p.marks.length-1]
     if(tracks.includes(i)&&!p.marks.includes(i)&&Math.abs(Math.floor(k/6)-Math.floor(i/6))+Math.abs(k%6-i%6)===1)p.marks.push(i)
     if(p.marks.includes(5))finish();else draw()
   })
 }
}
function navigate(){
 if(state.fall)return
 if(mode!=='game'||!state.target)return
 if(near(state,pc.x,pc.z)){auto=true;path=[];navTimer=0;return}
 auto=!auto;navTimer=0;path=[]
 if(auto)say('Иду к цели. Движение остановит автопоход.|Walking to the goal. Move to cancel.',2.4)
}
function guidance(dt){
 $('quest').classList.toggle('moving',auto)
 if($('routeInfo').dataset.walk!==String(auto)){
 $('routeInfo').dataset.walk=String(auto)
 $('routeInfo').textContent=auto?L('Автоход  •  коснись стика|Autowalk  •  touch stick'):L('Финалы|Endings')+'  '+endings.size+' / 7'
 }

 let el=$('marker'),goal=state.target
 canAct=canInteract()
 if(state.id in buoyLane)canAct=canAct&&state.age>=1.7&&Math.abs(boatPosition-buoyLane[state.id])<.26
 if(state.id in buoyLane){
  const side={[-1]:'Левый буй|Left buoy',[0]:'Средний буй|Center buoy',[1]:'Правый буй|Right buoy'}[buoyLane[state.id]]
  $('tutorial').textContent=L(side)
 }
 $('act').hidden=!canAct;el.hidden=!goal||!cfg.hints
 if(!goal||!cfg.hints)return
 el.classList.toggle('usable',canAct)
 if(canAct){
   const pt=v(...goal).project(cam)
   const inside=pt.z<1&&pt.z>0&&Math.abs(pt.x)<.71&&Math.abs(pt.y)<.55
   el.style.left=(inside?50+pt.x*50:50)+'%'
   el.style.top=(inside?40-pt.y*50:69)+'%'
   $('diamond').style.transform='none'
   el.classList.remove('edge')
   $('diamond').textContent='E'
   $('dist').textContent=L('Взаимодействовать|Interact')
   return
 }
 $('diamond').textContent=''
 navTimer-=dt
 if(navTimer<=0&&!auto){
  if(!path.length||dist(pc.x,pc.z,path[0][0],path[0][1])>.31)path=route(world,state,pc.x,pc.z)
  navTimer=.42
 }
 const point=state.id==='circle'&&path.length?path[0]:path.length>6?path[5]:null
 const p=point?v(point[0],1.32,point[1]):v(...goal)
 const front=p.clone().sub(cam.position).applyQuaternion(cam.quaternion.clone().invert())
 const screen=p.project(cam)
 let x=screen.x,y=screen.y
 const edge=front.z>=0||Math.abs(x)>.84||Math.abs(y)>.66
 if(edge){
   if(front.z>=0){x=front.x>0?1:-1;y=0}
   const k=Math.max(Math.abs(x)/.83,Math.abs(y)/.61,.0001);x/=k;y/=k
 }
 el.classList.toggle('edge',edge)
 $('diamond').style.transform='rotate('+(edge?45-Math.atan2(y,x)*180/PI:45)+'deg)'
 el.style.left=(50+x*50)+'%';el.style.top=(50-y*50)+'%'
 $('dist').textContent=dist(pc.x,pc.z,goal[0],goal[2]).toFixed(1)+L(' м| m')
}
function leap(landing=null){
 if(mode!=='game'||state.area!=='ice'||state.fall||state.jump||margin(pc.x,pc.z)<=0)return
 if(!landing&&mobile&&onRaft(pc.x,pc.z)&&pc.z< -6.62&&cos(yaw)>.76&&pc.x<.55)landing=[-1.18,-8.77]
 const [x,z]=landing||[pc.x-2.04*sin(yaw),pc.z-2.04*cos(yaw)]
 state.jump={x:pc.x,z:pc.z,dx:x-pc.x,dz:z-pc.z,t:0}
 if(!landing){auto=false;path=[]}
 sound('rustle',.32)
}
function blink(value){
 const eye=$('eyelids')
 eye.hidden=value<=.001
 if(!eye.hidden)eye.style.setProperty('--shut',Math.round(value*52)+'%')
}
function blast(dt){
 if(state.arcAge<0){
  if(state.boom<0||pc.z<2.42||pc.x<1.96||pc.x>4.05)return
  state.arcAge=0
  state.knockback={x:pc.x,z:pc.z}
  path=[];navTimer=0
  sound('tv_burst',.56,.89);sound('ear_ring',.10)
 }
 state.arcAge+=dt
 if(!state.knockback)return
 const t=state.arcAge,p=state.knockback,u=clamp((t-.11)/.36)
 const k=1-(1-u)**3
 const x=p.x+(2.14-p.x)*k,z=p.z+(3.04-p.z)*k
 // Sweep, including long frames. Never land inside a wall or a cabinet.
 const steps=Math.ceil(Math.hypot(x-pc.x,z-pc.z)/.04)
 for(let i=steps;i>0;i--){
  const X=pc.x+(x-pc.x)/i,Z=pc.z+(z-pc.z)/i
  if(free(world,state,X,Z,true)){pc.x=X;pc.z=Z}else break
 }
 const shut=clamp((t-.26)/.15)*clamp((1.52-t)/.60)
 blink(shut)
 cam.position.set(pc.x,1.52-.23*k*clamp((1.75-t)/.6),pc.z)
 cam.rotation.set(pitch+(cfg.fx?.12*sin(u*PI):0),yaw,cfg.fx?-.105*sin(k*PI*.8)*clamp((1.52-t)/.48):0,'YXZ')
 cam.updateMatrixWorld()
 if(t>=1.56){blink(0);state.knockback=null;path=[];navTimer=0;save()}
}
function walk(dt){
 if(state.knockback)return
 if(state.jump){
   const j=state.jump,u=clamp((j.t+=dt)/.73)
   pc.x=j.x+j.dx*u;pc.z=j.z+j.dz*u
   cam.position.set(pc.x,1.52+2.12*u*(1-u),pc.z)
   cam.rotation.set(pitch,yaw,0,'YXZ');cam.updateMatrixWorld()
   if(u>=1){state.jump=null;navTimer=0;if(margin(pc.x,pc.z)>0)sound('latch',.25)}
   return
 }
 let x=Number(keys.has('KeyD'))-Number(keys.has('KeyA'))+stick.x,z=Number(keys.has('KeyS'))-Number(keys.has('KeyW'))+stick.z
 const mag=Math.hypot(x,z)
 if(mag>.12)auto=false
 let dx=(x*cos(yaw)+z*sin(yaw))/Math.max(1,mag),dz=(-x*sin(yaw)+z*cos(yaw))/Math.max(1,mag)
 let stride=(state.area==='fire'?0.51*(state.arcAge>=0?.70:1)*(1-.22*state.heat):1.02)*dt
 const before=[pc.x,pc.z]
 if(auto){
   if(navTimer<=0&&(!path.length||state.id!=='circle')){path=route(world,state,pc.x,pc.z);navTimer=3}
   if(state.id==='circle'&&path[0]?.[2]&&dist(pc.x,pc.z,...path[0].slice(0,2))<.091){
     const landing=path.shift()[2]
     yaw=Math.atan2(pc.x-landing[0],pc.z-landing[1]);pitch=-.32
     leap(landing);return
   }
   while(path.length&&dist(pc.x,pc.z,path[0][0],path[0][1])<(path.length===1?.002:.07))path.shift()
   const arrived=near(state,pc.x,pc.z)
   const g=!arrived&&path.length?path[0]:[state.target[0],state.target[2]],a=g[0]-pc.x,b=g[1]-pc.z,len=Math.hypot(a,b)
   const r=Math.atan2(-a,-b)-yaw,diff=Math.atan2(sin(r),cos(r))
   yaw+=diff*clamp(dt*7.4)
   pitch+=((arrived?Math.atan2(state.target[1]-1.52,len):-.16)-pitch)*clamp(dt*6)
   dx=dz=0
   if(arrived){if(Math.abs(diff)<.06)auto=false}
   else if(path.length&&Math.abs(diff)<1.05){dx=a/len;dz=b/len;stride=Math.min(stride,len)}
   else if(!path.length){auto=route(world,state,pc.x,pc.z).length>0;navTimer=0}
 }
 if(free(world,state,pc.x+dx*stride,pc.z,!auto))pc.x+=dx*stride
 if(free(world,state,pc.x,pc.z+dz*stride,!auto))pc.z+=dz*stride
 const change=dist(...before,pc.x,pc.z)
 if(change>.00001){
   moveTime+=change*5.65;nextStep-=change
   if(nextStep<=0){if(cfg.steps)step(state.area);nextStep=.82}
 }
 bob+=(Number(change>.001)-bob)*clamp(dt*9)
 const sway=cfg.fx?bob:0
 cam.position.set(pc.x,1.52+.023*sin(moveTime)*sway+(state.area==='ice'&&onRaft(pc.x,pc.z)?heave(time):0),pc.z)
 cam.rotation.set(pitch,yaw,.007*cos(moveTime*.5)*sway,'YXZ')
 cam.updateMatrixWorld()
}
function recover(){
 state.fall=null
 $('submerged').style.opacity='0'
 resetInput()
 start(saved)
 walk(0)
 say('Снова на льду. Держись середины.|Back on the ice. Stay near the centre.',2.8)
}
function tick(dt){
 if(state.fall){
  dive(cam,state.fall,dt,state.fx,sound)
  if(state.fall.t>=6.25)recover()
  return
 }
 state.age+=dt;elapsed+=dt
 if(!isFixed(state.area))walk(dt)
 if(state.area==='ice'){
  const gap=margin(pc.x,pc.z)
  if(gap<=0&&!state.jump){
   state.fall=loseFooting(world,pc,cam);state.fall.fov=cam.fov
   resetInput();hud.hidden=true;$('glitch').hidden=true;$('saving').getAnimations?.().forEach(a=>a.cancel())
   sound('ice_crack',.67);return
  }
  if(gap>1.12&&saved?.idx===idx&&Math.abs(pc.z-saved.z)>5)save()
 }
 if(state.cameraTarget){cam.position.set(...state.cameraTarget);cam.lookAt(0,1.8,-3.14)}
 if(state.area==='crossing'){boatPosition+=(boatLane-boatPosition)*clamp(dt*4);state.laneVisual=boatPosition}
 if(state.id==='fifthPhoto'&&state.age>=8){finish('print');return}
 if(state.id==='liftZero'&&state.age>=15){finish('lost');return}
 if(state.area==='fire'){
   state.fire+=dt
   blast(dt)
   const exposure=world.heatAt(pc.x,pc.z,state.fire)
   state.heat+=(exposure-state.heat)*clamp(dt*3)
   if(!state.knockback)state.health=clamp(state.health+dt*(state.heat>.42?-7*state.heat:3),0,100)
   state.cough-=dt
   if(state.heat>.58&&state.cough<=0){
     say('Жар! Отойди от огня.|Too hot! Move away.',1.5)
     sound('rustle',.38,.68,0,.45)
     state.cough=3
   }
   if(state.health<=0){
     pc.x=-4;pc.z=.37;yaw=-1.19;pitch=-.13
     state.health=100;state.heat=0;state.fire=0;state.boom=-1;state.arcAge=-1;state.knockback=null;blink(0)
     resetInput();flash();say('Слишком жарко. Держись середины прохода.|Too hot. Stay in the middle of the passage.')
     save()
   }
   $('heat').textContent=L('Здоровье |Health ')+Math.ceil(state.health)+'%   ·   '+L('Жар |Heat ')+Math.round(state.heat*100)+'%'
   $('heatShade').style.opacity=state.heat*.84
   $('heat').style.setProperty('--hp',state.health+'%')
   if(state.boom<0&&pc.x> -2.8)state.boom=0
   if(state.boom>=0)state.boom+=dt
   if(cfg.fx&&state.boom>.66&&state.boom<1.24)cam.rotation.z+=.046*sin(state.boom*48)*(1.24-state.boom)
 }
 if(state.id==='letter'&&pc.x> -1.0&&!knocked){state.jolt=.32;knocked=true}
 state.jolt=Math.max(0,state.jolt-dt)
 $('glitch').hidden=!(cfg.fx&&state.id==='trail'&&state.age>.48&&state.age<.68)
 guidance(dt)
 tip-=dt
 if(tip<=0&&$('notice').textContent)$('notice').textContent=''
 if(state.area!=='crossing')$('tutorial').textContent=state.id==='circle'&&cfg.hints?L(iceHint(pc.z)):state.id==='clock'?L(mobile?'Слева — ходьба, справа — обзор|Move on the left, look on the right':'WASD · Зажми мышь для обзора · E|WASD · Drag to look · E'):state.id==='door'?L('Нажми на задание для автоподхода|Tap the objective to walk there'):auto?L('Иду к цели|Walking to target'):''
}
function release(e){
 if(e.pointerId===look.id)look.id=null
 if(e.pointerId===stick.id){stick.x=stick.z=0;stick.id=null;$('stick').firstElementChild.style.transform=''}
}
$('touch').onpointerdown=e=>{
 if(mode!=='game'||state.fall||isFixed(state.area))return
 const touch=mobile&&e.clientX<innerWidth*.43
 $('touch').setPointerCapture(e.pointerId)
 if(touch&&stick.id===null){
   const r=$('stick').getBoundingClientRect()
   Object.assign(stick,{id:e.pointerId,sx:r.left+r.width/2,sy:r.top+r.height/2,r:r.width*.38})
   if(Math.hypot(e.clientX-stick.sx,e.clientY-stick.sy)>r.width*.89){stick.sx=e.clientX;stick.sy=e.clientY}
   movePointer(e)
 }else if(look.id===null){Object.assign(look,{id:e.pointerId,x:e.clientX,y:e.clientY});auto=false}
}
function movePointer(e){
 if(e.pointerId===stick.id){
   let x=e.clientX-stick.sx,z=e.clientY-stick.sy,d=Math.max(stick.r,Math.hypot(x,z))
   stick.x=x/d;stick.z=z/d
   $('stick').firstElementChild.style.transform='translate('+stick.x*stick.r+'px,'+stick.z*stick.r+'px)'
 }else if(e.pointerId===look.id){
   let k=cfg.sense*.00004*(mobile?1.48:1)
   yaw-=(e.clientX-look.x)*k;pitch=clamp(pitch-(e.clientY-look.y)*k,-1.29,1.21)
   look.x=e.clientX;look.y=e.clientY
 }
}
$('touch').onpointermove=movePointer
for(const evt of ['pointerup','pointercancel','lostpointercapture'])$('touch').addEventListener(evt,release)
function steer(delta){if(mode==='game'&&state.area==='crossing')boatLane=clamp(boatLane+delta,-1,1)}
click('boatLeft',()=>steer(-1));click('boatRight',()=>steer(1))
click('jump',()=>leap());click('act',act);click('quest',navigate);click('pause',pause);click('book',()=>journal())
window.sealBack=()=>{
 if(mode==='menu')return false
 if(mode==='game')pause();else if($('back'))$('back').click();else if(mode==='end')menu()
 return true
}
window.sealSuspend=()=>{if(mode==='game')pause();resetInput();suspend()}
document.addEventListener('visibilitychange',()=>{if(document.hidden)window.sealSuspend()})
window.addEventListener('pagehide',()=>{if(mode==='game')save()})
window.addEventListener('blur',resetInput)
window.addEventListener('keydown',e=>{
 if(e.repeat)return
 if(e.code==='Escape'){window.sealBack();return}
 if(e.code==='KeyM'){toggleMute();say(cfg.muted?'Звук выключен|Muted':'Звук включён|Sound on',1.4)}
 if(mode==='game'){
   if(state.area==='crossing'&&['KeyA','KeyD','ArrowLeft','ArrowRight'].includes(e.code)){steer(['KeyA','ArrowLeft'].includes(e.code)?-1:1);return}
   keys.add(e.code)
   if(e.code==='Space'&&state.area==='ice'){e.preventDefault();leap();return}
   if(e.code==='KeyE'||e.code==='Space'){e.preventDefault();act()}
   if(e.code==='KeyQ')navigate()
   if(e.code==='KeyT')journal()
 }else if(e.code==='KeyE'&&$('ok')&&!$('ok').disabled)$('ok').click()
})
window.addEventListener('keyup',e=>keys.delete(e.code))
window.addEventListener('resize',resize)
$('gl').addEventListener('webglcontextrestored',()=>location.reload())
resize();light();menu()
function draw(dt){
 const live=mode==='game',run=live||mode==='menu'||mode==='end'
 if(run){
   time+=dt;if(live)tick(dt)
   world.pixels=renderer.domElement.height
   for(const fn of world.perFrame)fn(time,dt,cam,state)
   world.ready&&renderer.render(scene,cam)
 }
 if(!live)$('glitch').hidden=true
 timer+=dt
 if(timer>.07){mix(state,cfg,!run&&mode!=='task',cam);timer=0}
}
let last=performance.now()
let due=last,measureStart=last,frames=0
function frame(now){
 const playing=mode==='game'||mode==='menu'||mode==='end'
 const interval=1000/(mode==='game'?cfg.fps:60)
 if(!(QA&&window.testManual)&&!document.hidden&&now+.35>=due){
   due=now-due>interval?now+interval:due+interval
   const delta=Math.min(.09,(now-last)*.001)
   last=now
   draw(Math.max(0,delta))
   $('meter').hidden=!cfg.stats||!playing
   if(playing)frames++
   if(!playing||now-measureStart>=1000){
     if(frames&&playing){
       const ms=(now-measureStart)/frames
       adapt(ms)
       $('meter').textContent=(1000/ms).toFixed(1)+' FPS · '+ms.toFixed(1)+' ms'
     }
     frames=0;measureStart=now
   }
 }
 requestAnimationFrame(frame)
}
draw(0);$('loading').hidden=true;requestAnimationFrame(frame)
if(QA)window.testing={save,read,canInteract,checkpoint,start,endings,stages,route:()=>route(world,state,pc.x,pc.z),scene,world:()=>world,state,pc,cam,cfg,renderer,quality,stage,enter,draw,near,mode:()=>mode,audioCheck,inspect:()=>({idx,auto,p:path.length,yaw,pitch,mode,canAct,choice}),move:n=>{for(let i=0;i<n;i++)if(mode==='game')tick(1/40)}}



