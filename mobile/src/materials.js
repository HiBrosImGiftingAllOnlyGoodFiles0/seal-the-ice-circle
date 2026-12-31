import * as T from 'three'
// Use local scripts as an offline transfer format. File-origin WebViews cannot
// reliably upload sibling file:// images to WebGL or fetch them with XHR.
const pending=new Map()
window.sealMap=(key,bytes)=>{
 const img=new Image()
 img.onload=()=>{pending.get(key)?.(img);pending.delete(key)}
 img.onerror=()=>{pending.delete(key);console.error('Decode failed',key)}
 img.src='data:image/jpeg;base64,'+bytes
}
function read(key){
 return new Promise(resolve=>{
  const script=document.createElement('script')
  pending.set(key,resolve)
  script.src='maps/'+key+'.js'
  script.onload=()=>script.remove()
  script.onerror=()=>{pending.delete(key);console.error('Missing map',key);script.remove()}
  document.head.appendChild(script)
 })
}
const cache=new Map()
let resolution
function texture(w,name,type,repeat){
 const key=name+type+'_'+w.textureSize
 if(resolution!==w.textureSize){cache.clear();resolution=w.textureSize}
 let base=w.tex[key]
 if(!base){
  const c=document.createElement('canvas');c.width=c.height=1
  const ctx=c.getContext('2d');ctx.fillStyle=type==='_normal'?'#8080ff':type?'#aaaaaa':'#c6c3bc';ctx.fillRect(0,0,1,1)
  base=w.tex[key]=new T.Texture(c)
  base.name=key;base.wrapS=base.wrapT=T.RepeatWrapping;base.anisotropy=w.level===3?4:2
  if(!type)base.colorSpace=T.SRGBColorSpace
  base.needsUpdate=true
  const copies=[base];base.hdCopies=copies
  if(!cache.has(key))cache.set(key,read(key))
  cache.get(key).then(image=>{for(const t of copies)t.dispose();base.image=image;for(const t of copies)t.needsUpdate=true})
 }
 if(repeat===1)return base
 const t=base.clone();base.hdCopies.push(t)
 t.repeat.set(...(Array.isArray(repeat)?repeat:[repeat,repeat]))
 return t
}
export function finishSurface(w,o,kind,repeat){
 const name=kind==='fabric'?'cloth':kind
 if(!['cloth','steel','oak','boards','wall','tile','char','ice'].includes(name))return false
 o.map=texture(w,name,'',repeat)
 if(w.level>1){
  o.normalMap=texture(w,name,'_normal',repeat)
  const strength=name==='wall'?1.17:name==='ice'?1.46:1.27
  o.normalScale=new T.Vector2(strength,strength)
  o.metalness=name==='steel'?.36:0
  o.roughness=name==='ice'?.46:name==='tile'?.61:.89
  if(w.level===3||['tile','ice','steel','boards'].includes(name))o.roughnessMap=texture(w,name,'_rough',repeat)
 }
 return true
}

