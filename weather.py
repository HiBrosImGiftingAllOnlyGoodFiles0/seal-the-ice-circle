"""Batched motes, snow and refracted light over the ice."""
from ursina import Entity, Mesh, Shader, color, Vec4
from panda3d.core import OmniBoundingVolume

weather_shader=Shader(name='polar_motes',language=Shader.GLSL,vertex="""#version 140
uniform mat4 p3d_ModelViewMatrix;
uniform mat4 p3d_ProjectionMatrix;
uniform vec4 environment;
uniform vec4 drift;
in vec4 p3d_Vertex;
in vec4 p3d_Color;
in vec2 p3d_MultiTexCoord0;
out vec2 uv;
out float opacity;
void main(){
  float id=float(gl_InstanceID)+1.;
  vec4 seed=fract(sin(vec4(87.21,43.47,119.13,53.2)*id)*4375.28);
  vec3 p=seed.xyz*vec3(18.,6.,18.);
  float t=environment.x, r=seed.w;
  float size=.012+.025*fract(39.*seed.x);
  if(drift.w>.5){
      p.x=mod(p.x+t*(.19+r*.35)-drift.x,18.)+drift.x-9.;
      p.z=mod(p.z+sin(t*.47+26.*r)-drift.z,18.)+drift.z-9.;
      p.y=mod(p.y-t*(.47+r*.57),6.);
      size*=1.64;
  }else{
      int room=gl_InstanceID%6;
      vec4 zone=room==0?vec4(-10.8,1.2,5.6,5.6):room==1?vec4(-5.,3.2,3.,1.6)
               :room<=3?vec4(-1.8,.2,10.6,7.6):room==4?vec4(3.2,-7.8,3.6,7.6):vec4(7.2,-5.8,3.6,3.6);
      p.xz=zone.xy+zone.zw*seed.xz;
      p.y=seed.y*2.28+.14;
      p+=vec3(.11,.16,.05)*sin(t*.82+vec3(r,p.z,p.x)*9.);
  }
  uv=p3d_MultiTexCoord0;
  vec4 v=p3d_ModelViewMatrix*vec4(p,1.);
  opacity=mix(.48,.88,drift.w)*smoothstep(.18,.6,-v.z)*(.75+.24*sin(t*1.2+15.*r));
  v.xy+=(uv-.5)*size;
  gl_Position=p3d_ProjectionMatrix*v;
  if(fract(id*.618034)>environment.w/3.)gl_Position=vec4(2.,2.,2.,1.);
}
""",fragment="""#version 140
in vec2 uv;
in float opacity;
uniform vec4 drift;
out vec4 fragColor;
void main(){
  float d=length(uv-.5);
  float alpha=1.-smoothstep(.025,.49,d);
  fragColor=vec4(mix(vec3(.79,.82,.83),vec3(.78,.95,1.),drift.w),opacity*alpha);
}
""")
sky_shader=Shader(name='ice_sky',language=Shader.GLSL,vertex="""#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
in vec4 p3d_Vertex;
in vec2 p3d_MultiTexCoord0;
out vec2 uv;
void main(){
  uv=p3d_MultiTexCoord0;
  gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;
}
""",fragment="""#version 130
uniform vec4 environment;
in vec2 uv;
out vec4 fragColor;
void main(){
 float t=environment.x*.16;
 float x=uv.x*12.,y=uv.y;
 float edge=.24+.085*sin(x+t)+.023*sin(6.*x+t)+.007*cos(x*24.);
 float d=y-edge;
 float curtain=smoothstep(-.013,.04,d)*exp(-8.*abs(d))*(.62+.14*sin(70.*x+t)+.12*sin(172.*x));
 vec3 c=mix(vec3(.16,.29,.36),vec3(.023,.046,.12),smoothstep(.04,.65,y));
 c+=mix(vec3(.08,.6,.54),vec3(.37,.14,.53),smoothstep(.01,.23,d))*curtain;
 vec2 p=uv*vec2(500.,200.);
 float h=fract(sin(dot(floor(p),vec2(14.54,74.93)))*14327.);
 c+=step(.979,h)*(1.-smoothstep(.01,.18,length(fract(p)-.5)))*.74;
 fragColor=vec4(c,1.);
}
""")

class Weather:
    def __init__(self,world,mode):
        self.snow=mode=='snow'
        self.mesh=Entity(parent=world,model='quad',shader=weather_shader,
                         add_to_scene_entities=False,double_sided=True)
        self.mesh.setInstanceCount(1120 if self.snow else 392)
        self.mesh.set_depth_write(False)
        self.mesh.set_shader_input('drift',Vec4(0,0,0,float(self.snow)))
        self.mesh.node().set_bounds(OmniBoundingVolume());self.mesh.node().set_final(True)
        if self.snow:
            Entity(parent=world,model='quad',position=(0,18,59),scale=(148,45),shader=sky_shader,
                   double_sided=True,add_to_scene_entities=False)
    def update(self,player,enabled):
        self.mesh.enabled=enabled
        if enabled and self.snow:self.mesh.set_shader_input('drift',Vec4(player.x,0,player.z,1))

