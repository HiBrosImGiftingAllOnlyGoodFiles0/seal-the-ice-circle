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
      p.x=mod(p.x+t*(3.1+r*2.2)+1.85*sin(t*.82)-drift.x,18.)+drift.x-9.;
      p.z=mod(p.z+sin(t*.47+26.*r)-drift.z,18.)+drift.z-9.;
      p.y=mod(p.y-t*(1.29+r*.63),6.);
      size*=1.71;
  }else{
      int room=gl_InstanceID%9;
      vec4 zone=room==0?vec4(-10.8,1.2,5.6,5.6):room==1?vec4(-5.,3.2,3.,1.6)
               :room==8?vec4(-.72,-5.78,3.48,3.46):room==7?vec4(-10.6,2.,5.,4.6):room<=3||room==6?vec4(-1.8,.2,10.6,7.6):room==4?vec4(3.2,-7.8,3.6,7.6):vec4(7.2,-5.8,3.6,3.6);
      p.xz=zone.xy+zone.zw*seed.xz;
      size*=.54+.82*r;
      p.y=seed.y*2.28+.14;
      p+=vec3(.11,.16,.05)*sin(t*.82+vec3(r,p.z,p.x)*9.);
  }
  uv=p3d_MultiTexCoord0;
  vec4 v=p3d_ModelViewMatrix*vec4(p,1.);
  opacity=mix(.71,.88,drift.w)*smoothstep(.18,.6,-v.z)*(.75+.24*sin(t*1.2+15.*r));
  v.xy+=(uv-.5)*size;
  if(drift.w>.5){v.x+=(uv.y-.5)*size*2.47;v.y-=(uv.y-.5)*size*1.57;}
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
class Weather:
    def __init__(self,world,mode):
        self.snow=mode=='snow'
        self.mesh=Entity(parent=world,model='quad',shader=weather_shader,
                         add_to_scene_entities=False,double_sided=True)
        self.mesh.setInstanceCount(4700 if self.snow else 1350)
        self.mesh.set_depth_write(False)
        self.mesh.set_shader_input('drift',Vec4(0,0,0,float(self.snow)))
        self.mesh.node().set_bounds(OmniBoundingVolume());self.mesh.node().set_final(True)
    def update(self,player,enabled):
        self.mesh.enabled=enabled
        if enabled and self.snow:self.mesh.set_shader_input('drift',Vec4(player.x,0,player.z,1))

