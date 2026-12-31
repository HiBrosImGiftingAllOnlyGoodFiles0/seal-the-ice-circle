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
        self.bits=[]
        for i in range(34):
            s=prop(parent=self.root,model='cube',scale=(.018,.079,.019),shader=unlit_shader,
                   color=color.rgb32(255,199,86) if i%3 else color.rgb32(180,242,255))
            self.bits.append((s,Vec3(-rng.uniform(.3,2.56),rng.uniform(-1.2,3),rng.uniform(-1.4,1.4))))
    def update(self,t):
        t=max(0,t-.15)
        if t==0:return
        if not self.root.enabled and t<.95:
            self.g['sound']('impact')
            self.root.enabled=True
        u=min(1,t/.62)
        self.lid.position=(6.575-.72*u,1.73-1.695*u*u,-1.59-.57*u)
        self.lid.rotation_z=90*u
        self.root.enabled=t<.95 and bool(self.g['settings']['effects'])
        if self.root.enabled:
            for i,(s,v) in enumerate(self.bits):
                s.position=v*t+Vec3(0,-5*t*t,0)
                s.rotation_z=230*t+i*97
                s.enabled=s.y>-1.63 and t<.58+i*.011
