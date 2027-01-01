import * as T from 'three'

// A single sky/water shader intersects the ocean analytically. There is no
// foreground shelf or finite rectangular water mesh for the camera to cross.
export function morningSea(w,pup,boat){
 const tex=w.tex.sunrise=new T.TextureLoader().load(POLAR_IMAGE)
 tex.wrapS=tex.wrapT=T.RepeatWrapping
 const u={weatherMap:{value:tex},seconds:{value:0},wake:{value:new T.Vector2()},skiff:{value:new T.Vector2()}}
 const sky=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:u,
 vertexShader:`varying vec3 ray;
 void main(){ray=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec3 ray;
 uniform sampler2D weatherMap;
 uniform float seconds;
 uniform vec2 wake,skiff;
 vec3 sun=normalize(vec3(.29,.099,-1.));
 vec3 dawn(vec3 d){
   float h=max(0.,d.y);
   float glow=clamp(dot(d,sun),0.,1.);
   vec3 low=mix(vec3(.91,.60,.52),vec3(1.,.77,.42),pow(glow,6.));
   vec3 sky=mix(low,vec3(.17,.37,.59),1.-exp(-4.2*h));
   vec2 q=d.xz*.06/(.045+h)+vec2(seconds*.0013,0.);
   float cloud=texture2D(weatherMap,q).b*.63+texture2D(weatherMap,q*3.64).b*.26+texture2D(weatherMap,q*13.6).b*.11;
   float a=smoothstep(.36,.71,cloud)*smoothstep(.01,.18,h);
   sky=mix(sky,vec3(.89,.83,.88)-vec3(.29,.31,.29)*cloud+vec3(.36,.155,.058)*pow(glow,9.),a*.86);
   sky+=vec3(.34,.21,.07)*pow(glow,88.)+vec3(1.,.92,.66)*smoothstep(.99935,.99958,glow);
   float ridge=.033*texture2D(weatherMap,vec2(d.x*1.8,.31)).b+.008*sin(d.x*68.)+.09*pow(abs(d.x),1.6);
   return mix(vec3(.44,.47,.57)+.22*glow,sky,smoothstep(ridge-.002,ridge+.002,h));
 }
 float ripple(float r,float wave){
   float band=fract(r*3.6-seconds*.94+wave*.12);
   return (1.-smoothstep(.015,.095,abs(band-.5)))*(1.-smoothstep(.19,.92,r));
 }
 void main(){
   vec3 d=normalize(ray);
   vec3 c=dawn(d);
   if(d.y<0.){
     vec2 p=cameraPosition.xz+d.xz*min(105.,(cameraPosition.y+.05)/max(.001,-d.y));
     vec2 wave=texture2D(weatherMap,p*vec2(.077,.152)+seconds*.016).rg+
       texture2D(weatherMap,p.yx*vec2(.37,.16)-seconds*.023).gr-1.;
     vec3 n=normalize(vec3(wave.x*.19,1.,wave.y*.12+.017*sin(15.*p.y+seconds)));
     vec3 r=reflect(d,n);r.y=abs(r.y);
     float f=pow(1.-clamp(dot(-d,n),0.,1.),4.);
     vec3 water=mix(vec3(.056,.225,.29)+.044*wave.y,dawn(r),.17+.69*f);
     water+=vec3(1.,.62,.31)*pow(clamp(dot(r,sun),0.,1.),230.);
     water+=vec3(.26,.43,.47)*(ripple(distance(p,wake),wave.x)+.6*ripple(distance(p,skiff),wave.y));
     c=mix(c,water,smoothstep(.0,.023,-d.y));
   }
   gl_FragColor=vec4(c,1.);
 }`})
 const dome=w.mesh(new T.SphereGeometry(115,32,18),sky,0,0,0)
 dome.renderOrder=-10
 const light=new T.DirectionalLight(0xffd1a1,2.75)
 light.position.set(5,5,-4);w.scene.add(light)
 w.perFrame.push((t,_,cam)=>{
  dome.position.copy(cam.position)
  u.seconds.value=t
  u.wake.value.set(pup.position.x,pup.position.z)
  u.skiff.value.set(boat.position.x,boat.position.z)
 })
}

export function foldedBoat(w){
 const boat=w.group()
 const a=[0,.18,-.51],b=[0,.18,.51],left=[-.22,.13,0],right=[.22,.13,0]
 const foot=[0,-.035,-.27],tail=[0,-.035,.27],top=[0,.37,0]
 const triangles=[[a,left,foot],[foot,left,tail],[tail,left,b],[foot,right,a],[tail,right,foot],[b,right,tail],
   [left,a,top],[left,top,b],[right,b,top],[top,a,right]]
 const paper=[0xf1d9ad,0xfff0ca,0xe1b487,0xf4e0b7]
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(triangles.flat(2),3))
 g.setAttribute('color',new T.Float32BufferAttribute(triangles.flatMap((_,i)=>{
   const c=new T.Color(paper[i%4]).toArray();return [...c,...c,...c]
 }),3))
 g.computeVertexNormals()
 w.mesh(g,new T.MeshPhongMaterial({vertexColors:true,side:T.DoubleSide,shininess:7}),0,0,0,boat)
 boat.rotation.y=.83
 return boat
}
