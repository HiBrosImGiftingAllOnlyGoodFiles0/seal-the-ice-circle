
"""Procedural exterior surfaces and soft flame opacity, implemented in GLSL."""
from ursina import Shader

exterior_shader = Shader(name='night_exterior', language=Shader.GLSL, vertex='''#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelMatrix;
in vec4 p3d_Vertex;
in vec3 p3d_Normal;
out vec3 wp;
out vec3 wn;
void main() {
    wp=(p3d_ModelMatrix*p3d_Vertex).xyz;
    wn=normalize(mat3(p3d_ModelMatrix)*p3d_Normal);
    gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;
}
''', fragment='''#version 130
uniform vec4 p3d_ColorScale;
uniform int surface_type;
in vec3 wp;
in vec3 wn;
out vec4 fragColor;
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float noise(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
void main(){
 vec3 n=normalize(wn);
 vec3 base=p3d_ColorScale.rgb;
 if(surface_type==1){
   float grit=noise(wp.xz*95.);
   base=vec3(.10,.115,.13)*(.7+.6*grit);
 }else if(surface_type==2){
   vec2 uv=abs(n.z)>.5?wp.xy:wp.zy;
   float row=floor(uv.y/.23);
   vec2 cell=vec2(uv.x/.54+mod(row,2.)*.5,uv.y/.23);
   vec2 f=fract(cell);
   float mortar=max(step(f.x,.035),max(step(.975,f.x),max(step(f.y,.055),step(.94,f.y))));
   float brick=.68+.36*hash(floor(cell));
   base=mix(vec3(.30,.22,.17)*brick,vec3(.33,.34,.33),mortar);
   base*=.85+.17*noise(uv*70.);
 }else if(surface_type==3){
   vec2 uv=wp.xz;
   vec2 f=fract(uv*1.2);
   float seam=max(step(.985,f.x),step(.98,f.y));
   base=vec3(.28,.29,.28)*(.8+.25*noise(uv*38.))*(1.-seam*.6);
 }else if(surface_type==4){
   base=vec3(.045,.13,.065)*(.7+.5*noise(wp.xz*20.));
 }
 float moon=.22+.46*max(0.,dot(n,normalize(vec3(-.4,.8,-.3))));
 vec3 rgb=base*vec3(.62,.75,1.)*moon;
 vec3 lamp1=vec3(-4.,3.8,7.);
 vec3 lamp2=vec3(4.,3.8,7.);
 float d1=length(wp-lamp1),d2=length(wp-lamp2);
 float lit1=max(0.,dot(n,normalize(lamp1-wp)))*3./(1.+d1*d1*.1);
 float lit2=max(0.,dot(n,normalize(lamp2-wp)))*3./(1.+d2*d2*.1);
 rgb+=base*vec3(1.,.78,.49)*(lit1+lit2);
 if(surface_type==1){
   float puddle=smoothstep(.56,.72,noise(wp.xz*.8));
   rgb+=vec3(.09,.10,.12)*puddle;
   rgb+=vec3(.32,.24,.12)*puddle*(exp(-abs(wp.x+4.)*1.2)+exp(-abs(wp.x-4.)*1.2));
 }
 fragColor=vec4(clamp(rgb,0.,1.),p3d_ColorScale.a);
}
''', default_input={'surface_type':0})

flame_shader = Shader(name='soft_flame', language=Shader.GLSL, vertex='''#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
in vec4 p3d_Vertex;
in vec2 p3d_MultiTexCoord0;
out vec2 uv;
void main(){uv=p3d_MultiTexCoord0;gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;}
''', fragment='''#version 130
uniform float flame_time;
uniform float seed;
in vec2 uv;
out vec4 fragColor;
void main(){
 float y=uv.y;
 float sway=.10*sin(y*9.-flame_time*5.+seed);
 float width=max(.035,.43*(1.-y));
 float x=abs(uv.x-.5+sway*y);
 float edge=1.-smoothstep(width*.60,width,x);
 float alpha=edge*smoothstep(0.,.10,y)*(1.-smoothstep(.90,1.,y));
 vec3 rgb=mix(vec3(1.,.90,.43),vec3(1.,.16,.015),y);
 rgb=mix(rgb,vec3(1.,.98,.76),pow(max(0.,1.-x/max(width,.01)),4.)*(1.-y));
 fragColor=vec4(rgb,alpha*.94);
}
''', default_input={'flame_time':0.,'seed':0.})
