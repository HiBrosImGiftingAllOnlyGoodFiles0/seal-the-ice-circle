"""Objects and effects for the apartment. All positions are in apartment space."""
from math import sin,cos,tau
from random import Random
from ursina import Mesh,color,Vec3
from ursina.shaders import unlit_shader
from interior import Batch

def letter_table(g):
    world=g['world']
    prop=g['Prop']
    batch=Batch(world)
    b=batch.box
    brass=(218,165,89)
    b((-.87,.408,7.23),(1.73,.816,.98),(179,142,112),'oak')
    b((-.87,.84,7.23),(1.82,.06,1.03),(198,168,139),'oak')
    for i in range(3):
        b((-.87,.16+i*.26,6.719),(1.59,.227,.07),(165,127,95),'oak')
        b((-.87,.16+i*.26,6.667),(.31,.028,.047),brass,'steel')
    for x in (-.38,-1.52):
        g['model'](g['L']+'cup.obj',(x,.88,7.36),1.32,26,(223,202,168))
        b((x,.878,7.36),(.31,.008,.3),(111,72,47),'oak',yaw=21)
    # Low table under the screen. The glass stays low enough for the falling CRT.
    b((-.78,.34,1.38),(1.19,.056,.56),(151,99,71),'oak')
    for x in (-1.29,-.26):
        for z in (1.2,1.55):b((x,.164,z),(.047,.329,.047),(102,76,56),'oak')
    rng=Random(17)
    for i in range(19):
        a=rng.random()*tau
        r=rng.uniform(.06,.21)
        b((-.74+r*cos(a)*1.76,.38+rng.random()*.018,1.39+r*sin(a)),(.082,.014,.044),(129,193,171),'steel',rng.uniform(-18,18),a*57)
    for j in range(12):
        a=tau*j/12
        b((-1.124+.092*cos(a),.412,1.38+.092*sin(a)),(.043,.085+rng.random()*.052,.029),(83,143,119),'steel',yaw=-a*57)
    b((-.43,.423,1.51),(.21,.074,.078),(111,165,132),'steel',yaw=21)
    b((-.33,.423,1.47),(.028,.088,.096),brass,'steel',yaw=21)
    batch.build(g)
    letter=prop(parent=world,model='quad',position=(-.94,.876,7.1),rotation=(90,11,0),
                scale=(.793,.567),double_sided=True,shader=unlit_shader,color=color.rgb32(202,191,165))
    g['apply_tex'](letter,'assets/manuscript.jpg')
    return letter

def whirlpool(g):
    # Spiral ribbons share one mesh. They lie just above the water, inside the narrow rim.
    verts=[];cols=[]
    for arm in range(7):
        for j in range(72):
            for k,side in [(0,0),(1,0),(1,1),(0,0),(1,1),(0,1)]:
                t=(j+k)/72
                a=arm*tau/7+t*6.7
                r=.017+.418*t+side*.051*sin(t*3.14)
                verts.append((cos(a)*r,t*.021,sin(a)*r))
                cols.append(color.rgba32(111+int(t*120),209,255,round(218*(1-t**4))))
    return g['Prop'](parent=g['world'],position=g['PORTAL_POS'],model=Mesh(vertices=verts,colors=cols),
                     double_sided=True,shader=unlit_shader)

class Breaker:
    def __init__(self,g):
        self.g=g
        prop=g['Prop']
        self.lid=prop(parent=g['world'],model='cube',position=(6.575,1.73,-1.59),
                      scale=(.044,.568,.58),shader=g['world_shader'],color=color.rgb32(124,138,144))
        g['surface'](self.lid,'steel')
        self.root=prop(parent=g['world'],position=(6.5,1.72,-1.59),enabled=False)
        rng=Random(88)
        self.fired=False
        self.stunned=False
        self.reeling=False
        self.origin=None
        from ursina import Shader
        from panda3d.core import OmniBoundingVolume
        # One draw for all trails. Vertex xyz encodes velocity and UV encodes
        # launch time and the trailing endpoint.
        shader=Shader(language=Shader.GLSL,vertex='''#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform float age;
in vec4 p3d_Vertex,p3d_Color;
in vec2 p3d_MultiTexCoord0;
out vec4 light;
void main(){
 float a=max(0.,age-p3d_MultiTexCoord0.x);
 float tail=abs(p3d_MultiTexCoord0.y)-1.;
 float t=max(0.,a-tail*.042);
 vec3 p=p3d_Vertex.xyz*t;
 p.y-=4.905*t*t;
 vec4 clip=p3d_ModelViewProjectionMatrix*vec4(p,1.);
 vec2 v=(p3d_ModelViewProjectionMatrix*vec4(p3d_Vertex.xyz-vec3(0.,9.81*t,0.),0.)).xy;
 vec2 side=vec2(-v.y,v.x)/max(.0001,length(v));
 clip.xy+=sign(p3d_MultiTexCoord0.y)*side*(.0019-.0013*tail)*clip.w;
 gl_Position=clip;
 light=vec4(p3d_Color.rgb,(1.-tail*.6)*(1.-smoothstep(.47,1.14,a)));
}''',fragment='''#version 130
in vec4 light;
out vec4 fragColor;
void main(){fragColor=light;}
''')
        v=[];c=[];uv=[];edges=[]
        for i in range(196):
            velocity=(-rng.uniform(.5,5.25),rng.uniform(-2.2,3.5),rng.uniform(-3.2,3.2))
            delay=rng.random()*.19
            rgb=(1.,rng.uniform(.55,.98),.26,1.) if i%4 else (.44,.9,1.,1.)
            v.extend([velocity]*4);c.extend([rgb]*4);uv.extend([(delay,k) for k in (-1,1,2,-2)])
            edges.append((4*i,4*i+1,4*i+2,4*i+3))
        self.sparks=prop(parent=self.root,model=Mesh(vertices=v,triangles=edges,colors=c,uvs=uv,mode='triangle'),double_sided=True,shader=shader)
        self.sparks.set_depth_write(False)
        self.sparks.model.node().setBounds(OmniBoundingVolume())
        self.sparks.model.node().setFinal(True)
        self.sparks.set_shader_input('age',0.)
    def update(self,t):
        t=max(0,t-.15)
        if not t:return
        g=self.g;p=g['player'];scale=g['HOME_SCALE']
        if not self.fired:
            self.fired=True
            g['sound']('impact');g['sound']('ear_ring')
            if 3.12<p.x/scale<6.9 and -2.25<p.z/scale<1.68:
                self.origin=Vec3(p.position)
                self.reeling=True
        u=min(1,t/.62)
        self.lid.position=(6.575-.72*u,1.73-1.695*u*u,-1.59-.57*u)
        self.lid.rotation_z=90*u
        self.root.enabled=t<1.33 and bool(g['settings']['effects'])
        if self.root.enabled:self.sparks.set_shader_input('age',float(t))
        self.stunned=self.reeling and t<1.56
        if not self.stunned:return
        # Stay inside the hall, away from the live cables and both door jambs.
        u=max(0,min(1,(t-.1)/.36));k=1-(1-u)**3
        goal=Vec3(3.62*scale,self.origin.y,-1.37*scale)
        p.position=self.origin+(goal-self.origin)*k
        g['camera'].rotation_z=4.6*sin(k*2.8)*min(1,(1.56-t)/.49) if g['settings']['effects'] else 0
        p.camera_pivot.y=1.78-.28*k*min(1,(1.56-t)/.51)
    def finish_frame(self):
        if not self.reeling:return
        g=self.g
        g['player'].speed*=.70
        if self.stunned:
            age=g['aftermath'].collapse.time-g['aftermath'].collapse.hall-.15
            blink=max(0,min(1,(age-.26)/.15,(1.52-age)/.6))
            g['shade'].color=color.rgba32(0,1,4,int(255*blink))
        else:
            g['camera'].rotation_z=0
