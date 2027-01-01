"""Four batched GPU particle layers with a shared fuel and hazard timeline."""
from ursina import Entity, Mesh, Shader, Vec3, Vec4, color
from panda3d.core import OmniBoundingVolume
import random,math

shader=Shader(name='embers_052',language=Shader.GLSL,vertex="""#version 130
uniform mat4 p3d_ModelViewMatrix;
uniform mat4 p3d_ProjectionMatrix;
uniform float burn_age;
uniform vec4 burn_mode;
uniform int layer;
in vec4 p3d_Vertex;
in vec4 p3d_Color;
in vec2 p3d_MultiTexCoord0;
out vec2 uv;
out float fade;
out float seed;
out float life;
void main(){
  uv=p3d_MultiTexCoord0;
  seed=p3d_Color.r*39.;
  float delay=p3d_Color.g*26.-4.;
  float t=p3d_Color.a<.5?burn_mode.y:burn_age;
  float height=p3d_Color.b*3.;
  float ignition=smoothstep(0.,.88,t-delay);
  vec3 center=p3d_Vertex.xyz;
  vec2 corner=uv-.5;
  life=fract(t*.29+seed);
  vec2 size;
  fade=ignition;
  if(layer==0){
     float h=height*(.99+.086*sin(seed+t*8.)+.057*sin(seed*4.+t*14.))*ignition;
     size=vec2(.68+.26*h,h);
     if(center.y>1.64){
         center.y=2.49-h*.48;
         uv.y=1.-uv.y;
     }else center.y+=h*.473;
  }else if(layer==1){
     center.y=min(2.34,center.y+.35+life*2.53);
     center.x+=life*(.44+.51*sin(seed+t*.67));
     center.z+=life*.52;
     size=vec2(.76+life*1.3,.7+1.07*life);
     fade*=sin(life*3.14159)*.75;
  }else{
     life=fract(seed+t*(layer==2?.67:.175));
     center.x+=(sin(seed+life*5.)*.5+.19)*life;
     center.z+=.56*cos(seed*5.+life*4.)*life;
     center.y+=layer==2?life*2.6:2.3-life*2.4;
     size=layer==2?vec2(.013,.064):vec2(.029,.024);
     fade*=sin(life*3.14159)*burn_mode.x;
  }
  vec4 view=p3d_ModelViewMatrix*vec4(center,1.);
  fade*=smoothstep(.15,.68,-view.z);
  view.xy+=corner*size;
  gl_Position=fade>.004 ? p3d_ProjectionMatrix*view : vec4(2.,2.,2.,1.);
}
""",fragment="""#version 130
in vec2 uv;
in float fade;
in float seed;
in float life;
uniform int layer;
uniform float burn_age;
uniform sampler2D grain_map;
out vec4 fragColor;
void main(){
  float t=burn_age;
  vec2 q=uv-.5;
  if(layer>=2){
     float a=1.-smoothstep(.09,.5,length(q));
     fragColor=vec4(layer==2?vec3(1.,.79,.24):vec3(.7,.66,.61),fade*a);
     return;
  }
  float n=texture(grain_map,uv*.79+vec2(seed+.12*sin(t+seed),-t*.64)).r;
  if(layer==1){
     n=texture(grain_map,uv*.45+vec2(.07*t+seed,-.125*t)).r;
     float mask=1.-smoothstep(.06,.5,length(q)+(.5-n)*.135);
     float plume=texture(grain_map,uv*.79+vec2(seed,-.23*t)).r;
     fragColor=vec4(mix(vec3(.31,.19,.116),vec3(.035,.038,.05),life),fade*mask*(.36+.68*n+.46*plume));
  }else{
     float y=uv.y;
     float x=abs(q.x+(.064*sin(y*9.-t*5.+seed)+.054*sin(18.*y-t*9.+seed))*y+.18*(n-.5));
     float edge=x*2.23+.86*y+.36*(.5-n)+.044*sin(34.*x+seed+t*8.);
     float a=(1.-smoothstep(.65,1.,edge))*(1.-smoothstep(.39,.5,abs(q.x)))*smoothstep(.0,.12,y)*(1.-smoothstep(.74,1.,y));
     vec3 rgb=mix(vec3(1.,.11,.006),vec3(1.,.59,.052),1.-smoothstep(.41,.89,edge));
     rgb=mix(rgb,vec3(1.,.985,.71),1.-smoothstep(.19,.57,edge));
     fragColor=vec4(rgb,fade*a);
  }
}
""",default_input={'layer':0})

class Inferno:
    def __init__(self,g):
        self.g=g
        self.fuel=[]
        self.layers=[]
        self.health=100.
        self.heat=0.
        self.next_sound=0.
        self.impact=-8.
        self.blaze=g['sound']('blaze',True)
        self.bed=g['sound']('fire_crackle',True)
        # Positions in the unscaled apartment. The clear strip follows the open doors.
        def spread(start,speed,path):
            for j,(x,y,z,h) in enumerate(path):
                if j:start+=math.dist(path[j-1][:3],(x,y,z))/speed
                self.fuel.append((x,y,z,h,start))
        spread(-3,1.41,[(-10.3,.12,2,2.19),(-9.1,.04,1.36,1.75),(-7.5,.44,1.52,2.13),(-6,.14,1.54,1.82)])
        spread(-2,1.4,[(-7.41,.64,5.81,1.85),(-8.6,.67,5.42,1.53),(-9.5,.53,5.93,1.45),(-10.19,.2,6.1,2.1)])
        spread(-1,1.44,[(8.44,.03,.56,1.68),(8.06,.92,2.18,1.61),(8.2,.85,3.38,1.61),(8.1,.1,4.86,2.4),(7.42,.13,6.2,2.12),(6.3,0,7.04,1.9)])
        spread(.2,1.3,[(-1.78,.28,7.34,1.53),(.57,.27,6.78,2.27),(1.82,.44,6.69,1.86)])
        spread(1,1.18,[(.36,.4,.68,1.98),(1.65,.1,.53,2.2),(2.65,.03,.47,1.73),(3.18,0,-.81,2.39),(3.38,.56,-1.67,1.77),(3.4,.16,-2.7,2.11),(3.28,0,-4,1.79),(3.29,.09,-5.38,1.85)])
        spread(3.7,1.37,[(6.65,.1,-.3,1.8),(6.66,0,-1.53,1.94),(6.65,0,-2.53,1.45),(7.66,.17,-3.01,1.43),(9.6,.21,-3.83,1.7)])
        spread(2.5,1.52,[(3.25,1.92,-1.62,.63),(4.27,1.85,-1.88,.68),(5.19,1.71,-2.51,.77),(6.16,1.79,-3.42,.69),(6.77,1.89,-4.33,.64)])
        spread(1.25,1.08,[(-.9,1.86,6.85,.72),(.23,1.84,6.34,.75),(1.37,1.86,5.75,.67),(2.74,1.81,4.81,.72),(3.36,1.89,3.78,.68)])
        self.extra=[(-.92,.18,1.94,1.58,1.28),(-.36,.41,1.24,1.77,1.62),
                    (2.47,.06,6.14,1.15,2.36),(3.55,.09,6.34,1.24,2.76),
                    (4.4,.08,6.22,1.42,3.16),(5.45,.05,6.31,1.46,3.55),
                    (7.21,.28,2.21,1.44,3.72)]
        self.rebuild()
        self.uniforms(0)

    def rebuild(self):
        g=self.g
        for e in self.layers:g['dispose_tree'](e)
        self.layers=[]
        rand=random.Random(217)
        level=g['lighting'].level
        for layer,count in enumerate((level+2,level*2+3,level*12,level*7)):
            v=[];c=[];uv=[]
            for j,(x,y,z,h,delay) in enumerate(self.fuel+self.extra):
                for i in range(count):
                    pos=(x+rand.uniform(-.48,.48),y,z+rand.uniform(-.38,.38))
                    v.extend([pos]*6)
                    c.extend([color.rgba(rand.random(),(delay+4+rand.random()*.34)/26,h*(1 if i==0 else rand.uniform(.52,1.07))/3,float(j<len(self.fuel)))]*6)
                    uv.extend([(0,0),(1,0),(1,1),(1,1),(0,1),(0,0)])
            e=Entity(parent=g['world'],model=Mesh(vertices=v,colors=c,uvs=uv),double_sided=True,shader=shader,add_to_scene_entities=False)
            e.set_shader_input('layer',layer)
            e.set_shader_input('grain_map',g['texload']('assets/surfaces/noise_256.jpg'))
            e.set_depth_write(False)
            e.set_bin('transparent',15+layer)
            e.node().set_bounds(OmniBoundingVolume());e.node().set_final(True)
            self.layers.append(e)

    def uniforms(self,t):
        scene=self.g['scene']
        scene.set_shader_input('burn_age',float(t))
        scene.set_shader_input('burn_mode',Vec4(float(self.g['settings']['effects']),self.impact,0,0))

    def update(self,dt,t):
        g=self.g
        self.uniforms(t)
        p=g['player']
        x,z=p.x/g['HOME_SCALE'],p.z/g['HOME_SCALE']
        heat=0.
        for j,(a,y,b,height,delay) in enumerate(self.fuel+self.extra):
            age=t if j<len(self.fuel) else self.impact
            if age<=delay or y>1.65: continue
            radius=1.22 if b<0 else 1.57
            heat=max(heat,(1-((x-a)**2+(z-b)**2)/radius**2)*min(1.,(age-delay)*1.4))
        self.heat+=(heat-self.heat)*min(1,dt*4)
        self.health=max(0,min(100,self.health+dt*(-15*self.heat if self.heat>.39 else 3.5)))
        if self.blaze:self.blaze.mix_gain=.24+.36*min(1,t/10)+.4*self.heat
        if self.bed:self.bed.mix_gain=.24+.31*self.heat
        if self.heat>.54 and t>=self.next_sound:
            self.next_sound=t+2.45
            g['sound']('rustle')
            g['announce']('Too hot! Step away from the flames.',1.75)
        if self.health<=0:
            self.health=100.;self.heat=0.
            g['aftermath'].collapse.breaker.reeling=False
            g['teleport']((-7.95,.05,3.92));p.rotation_y=90
            g['announce']('Try again. Keep to the middle of the corridor.',4)
        g['shade'].color=color.rgba32(139,26,5,int(self.heat*79))
        p.speed=.875*(1-.19*self.heat)
        g['assign_text'](g['hud'],f"Health {math.ceil(self.health)}%    /    Heat {int(self.heat*100)}%")
        if g['near'](g['DOOR_POS'],1.6):return True
        return False

