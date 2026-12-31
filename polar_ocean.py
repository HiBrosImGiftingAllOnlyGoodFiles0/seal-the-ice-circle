"""Open polar shelf. Visual edges and the playable span use the same outline."""
from pathlib import Path
from math import sin,cos,tau
from random import Random
from ursina import Mesh, Shader, Vec3, camera

shared=(Path(__file__).parent/'assets/ocean.glsl').read_text()
vertex="""#version 130
uniform mat4 p3d_ModelMatrix,p3d_ViewProjectionMatrix;
uniform float seconds;
in vec4 p3d_Vertex;
out vec3 pos;
void main(){
 pos=(p3d_ModelMatrix*p3d_Vertex).xyz;
 MOTION
 gl_Position=p3d_ViewProjectionMatrix*vec4(pos,1.);
}
"""
wave='pos.y+=.084*sin(pos.x*.91+pos.z*.48+seconds*1.91)+.047*sin(pos.z*1.22-seconds*1.6);'
def program(code,motion=''):
 return Shader(language=Shader.GLSL,vertex=vertex.replace('MOTION',motion),fragment="""#version 130
 out vec4 resultColor;in vec3 pos;uniform vec3 eyePos;
 uniform sampler2D p3d_Texture0,normal_map,rough_map;
 uniform float relief;
 """+shared+"""
 void main(){
 vec3 view=normalize(eyePos-pos);
 """+code+"""
 resultColor=vec4(rgb,1.);}
 """)
sky=program('vec3 rgb=eyePos.y<-.54?abyss(-view):horizon(-view);')
water=program('if(eyePos.y<-.54)discard;vec3 rgb=sea(pos,view);',wave)
frozen=program("""
 vec3 n=normalize(cross(dFdx(pos),dFdy(pos)));
 if(dot(n,view)<0.)n=-n;
 vec2 uv=(abs(n.y)>.62?pos.xz:(abs(n.x)>.65?pos.zy:pos.xy))*.244;
 vec2 delta=texture2D(normal_map,uv).rg*2.-1.;
 vec3 normal=normalize(n+relief*.52*(abs(n.y)>.62?vec3(delta.x,0.,delta.y):abs(n.x)>.65?vec3(0.,delta.y,delta.x):vec3(delta,0.)));
 vec3 albedo=texture2D(p3d_Texture0,uv).rgb;
 float rough=texture2D(rough_map,uv).r;
 float lit=max(0.,dot(normal,normalize(vec3(.58,.74,.37))));
 vec3 rgb=mix(vec3(.04,.26,.37),albedo,clamp(.4+.48*n.y+.27*lit,0.,1.))*(.66+.39*lit);
 vec3 r=reflect(-view,normal);
 rgb=mix(rgb,horizon(r),(.15+.46*pow(1.-max(0.,dot(normal,view)),4.))*(1.-rough*.66));
 rgb+=vec3(1.,.87,.7)*pow(max(0.,dot(r,sunDir())),98.)*.77;
 rgb*=vec3(.62,.62,.76);
 rgb+=vec3(.24,.09,.024)*lit*lit;
 float face=1.-smoothstep(.56,.91,n.y);
 float vein=smoothstep(.88,1.,sin(4.2*pos.y+.47*pos.x+.33*pos.z+sin(pos.x*.74+pos.z*.39)+delta.y*4.));
 float frost=smoothstep(.9,5.8,pos.y+1.8*n.y+albedo.b);
 rgb=mix(rgb,vec3(.035,.31,.45)+vec3(.21,.37,.36)*lit,.49*face);
 rgb+=vec3(.12,.23,.25)*face*vein*.21+vec3(.18,.25,.29)*frost*(.38+.62*max(0.,n.y));
 rgb=mix(rgb,vec3(.31,.323,.42),smoothstep(11.,64.,distance(eyePos,pos)));
 if(eyePos.y<-.54)rgb=mix(rgb,abyss(-view),smoothstep(.95,3.6,distance(eyePos,pos)));
""")
def span(z,side):
 return 3.55+.59*sin(z*.81+side)+.38*cos(z*1.91+side)+2.4*max(0,min(1,(z-23)/5))
class Ocean:
 def __init__(self,g,parent):
  self.time=0
  self.parent=parent
  self.wake(None,False)
  self.drift=[]
  self.player=g['player']
  rng=Random(817)
  parent.set_shader_input('weatherMap',g['texload']('assets/polar.png'))
  def make(model,shader=frozen,**kw):
   e=g['Prop'](parent=parent,model=model,shader=shader,double_sided=True,**kw)
   if shader==frozen:g['surface'](e,'ice')
   return e
  self.dome=make('sphere',sky,scale=218)
  self.dome.setDepthWrite(False);self.dome.setBin('background',0)
  vertices=[];faces=[]
  def quad(a,b,c,d):
   i=len(vertices);vertices.extend((a,b,c,d));faces.extend([(i,i+1,i+2),(i,i+2,i+3)])
  def flush(shader=frozen):
   e=make(Mesh(vertices=vertices.copy(),triangles=faces.copy()),shader)
   vertices.clear();faces.clear()
   return e
  for i in range(100):
   for j in range(160):
    def edge(q):return q*.53+q**3*.00048
    x,X=edge(i-50),edge(i-49)
    z,Z=13+edge((j-80)*.83),13+edge((j-79)*.83)
    quad((x,-.52,z),(X,-.52,z),(X,-.52,Z),(x,-.52,Z))
  flush(water)
  from leads import mesh
  self.raft=mesh(quad,flush)
  # Collision volume is inset visually via tick, keeping the seal route level.
  g['Prop'](parent=parent,model='cube',scale=(15,.4,51),position=(0,-.2,13.5),visible=False,collider='box')
  def berg(x,z,r,h):
   tall=h>2
   n=rng.randint(12,19) if tall else rng.randint(8,13)
   twist=rng.uniform(-.52,.52)
   base=[];foot=[];fault=[];shoulder=[];cap=[]
   for j in range(n):
    a=tau*j/n
    rr=r*rng.uniform(.68,1.14)
    dx,dz=cos(a)*rr,sin(a)*rr*.79
    slope=.7+.22*cos(a+twist*5)+rng.uniform(-.18,.19)
    def p(k,y):return (x+dx*k+twist*r*y,-.52+h*y,z+dz*k+.18*r*y)
    base.append((x+dx,-1.45,z+dz))
    foot.append(p(1.09,.06))
    fault.append(p(rng.uniform(.75,1.05),.26*slope))
    shoulder.append(p(rng.uniform(.5,.89) if tall else .95,.74*slope))
    cap.append(p(.33 if tall else .61,slope))
   peak=(x+twist*r,h*1.14-.52,z+.18*r)
   for i in range(n):
    for lower,upper in ((base,foot),(foot,fault),(fault,shoulder),(shoulder,cap)):
     quad(lower[i-1],lower[i],upper[i],upper[i-1])
    k=len(vertices);vertices.extend([cap[i-1],cap[i],peak])
    faces.append((k,k+1,k+2))
  # Foreground pinnacles frame the lead, leaving the guide and sunset clear.
  for x,z,r,h in [(-11,5,3.5,6),(12,13,4.4,8),(-12,23,4,7.7),(14,32,4.5,5.7),(-10,42,5,9),(10,48,4,6)]:
   berg(x,z,r,h)
   berg(x-1.9,z-2,r*.66,h*.56)
   berg(x+2,z+1,r*.58,h*.72)
  for i in range(72):
   a=i*2.4;d=rng.uniform(36,69)
   if abs(sin(a))<.31 and cos(a)>0:continue
   berg(sin(a)*d,13+cos(a)*d*1.31,rng.uniform(3,12),rng.uniform(1.5,10))
  for i in range(34):
   berg(rng.choice([-1,1])*rng.uniform(13,33),rng.uniform(-20,55),rng.uniform(1.6,5.5),rng.uniform(1,6))
  flush()
  for j in range(8):
   for i in range(2):
    z=2.4+j*3.22+i*.81
    berg((-1 if j%2 else 1)*(span(z,1)+2.65),z,.63+i*.3,.34)
   for i in range(28):
    z=rng.uniform(-21,48);side=rng.choice([-1,1]);r=rng.uniform(.16,1.28)
    berg(side*(span(z,side)+r+rng.uniform(3.7,17)),z,r,rng.uniform(.12,.49) if i%5 else rng.uniform(.56,1.7))
   self.drift.append(flush())
  self.tick(0)
 def wake(self,s,family):
  self.parent.set_shader_input('swimmer',Vec3(s.x,s.z,float(family)) if s else Vec3(500,500,0))
 def tick(self,dt):
  self.time+=dt
  p=self.player

  self.raft.y=-.081+.052*sin(self.time*1.46)
  self.dome.position=camera.world_position
  self.parent.set_shader_input('eyePos',Vec3(camera.world_position))
  self.parent.set_shader_input('seconds',float(self.time))
  for i,e in enumerate(self.drift):
   e.y=.156*sin(self.time*1.83+i);e.x=.27*cos(self.time*.37+i);e.z=.41*sin(self.time*.24+i*3)
