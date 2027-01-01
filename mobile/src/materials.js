import * as T from 'three'

// Each base/normal/roughness set is keyed by size. A failed transfer must
// always resolve, even when a WebView discards an old script during a level swap.
const transfers=new Map(),cache=new Map()
const small=BASE_MAPS
let resolution=0
window.sealMap=(key,data)=>transfers.get(key)?.(data)
function unpack(key){
 if(small[key])return Promise.resolve(small[key])
 return new Promise(resolve=>{
   const script=document.createElement('script')
   let timer
   const finish=value=>{
     if(transfers.get(key)!==finish)return
     clearTimeout(timer);transfers.delete(key);script.remove();resolve(value)
   }
   transfers.set(key,finish)
   script.src='maps/'+key+'.js'
   script.onload=script.onerror=()=>finish(null)
   timer=setTimeout(()=>finish(null),3500)
   document.head.appendChild(script)
 })
}
function decode(data,n){
 if(!data)return Promise.resolve(null)
 return new Promise(resolve=>{
   const img=new Image()
   const done=value=>{clearTimeout(timer);img.onload=img.onerror=null;resolve(value)}
   const timer=setTimeout(()=>done(null),4500)
   img.onload=()=>done(img.naturalWidth===n&&img.naturalHeight===n?img:null)
   img.onerror=()=>done(null)
   img.src='data:image/jpeg;base64,'+data
 })
}
async function read(key,n){
 const hi=await decode(await unpack(key),n)
 if(hi)return hi
 console.warn('Using bundled material',key)
 return decode(small[key.replace(/_\d+$/,'_256')],256)
}
function texture(w,name,type,repeat){
 const n=w.textureSize,key=name+type+'_'+n
 if(resolution!==n){cache.clear();resolution=n}
 let entry=w.surfaceData.get(key)
 if(!entry){
  const source=new T.Source()
  entry={source,maps:new Map()}
  w.surfaceData.set(key,entry)
  if(!cache.has(key))cache.set(key,read(key,n))
  const work=cache.get(key).then(image=>{
    if(w.disposed)return
    if(!image){
     cache.delete(key)
     image=document.createElement('canvas');image.width=image.height=4
     const ctx=image.getContext('2d')
     ctx.fillStyle=type==='_normal'?'#8080ff':type?'#aaa':'#b7b7b7';ctx.fillRect(0,0,4,4)
     console.error('Image decode unavailable',key)
    }
    // Upload once, only after decode. No resize of immutable 1x1 GL storage.
    source.data=image
    for(const tex of entry.maps.values())tex.needsUpdate=true
  })
  w.materialJobs.push(work)
 }
 const dims=Array.isArray(repeat)?repeat:[repeat,repeat]
 const id=dims.join('/')
 if(!entry.maps.has(id)){
  const t=new T.Texture()
  t.source=entry.source
  t.name=key;t.wrapS=t.wrapT=T.RepeatWrapping
  t.colorSpace=type?T.NoColorSpace:T.SRGBColorSpace
  t.anisotropy=w.level===3?4:2
  t.repeat.set(...dims)
  if(t.image)t.needsUpdate=true
  entry.maps.set(id,t)
 }
 return entry.maps.get(id)
}
export function finishSurface(w,o,kind,repeat){
 const name=kind==='fabric'?'cloth':kind
 if(!['cloth','steel','oak','boards','wall','tile','char','ice'].includes(name))return false
 o.map=texture(w,name,'',repeat)
 o.normalMap=texture(w,name,'_normal',repeat)
 const strength=({wall:1.24,cloth:.83,ice:1.45,tile:1.33,steel:1.46,boards:1.18,oak:1.23,char:1.08})[name]
 o.normalScale=new T.Vector2(strength,strength)
 if(w.level>1){
  o.metalness=name==='steel'?.48:0
  o.roughness=name==='ice'?.56:name==='tile'?.68:.96
  if(w.level===3||['tile','ice','steel','boards'].includes(name))o.roughnessMap=texture(w,name,'_rough',repeat)
 }
 return true
}
