"""Physical props and camera rigs for the second night."""
from math import sin,cos,pi
from random import Random
from ursina import Entity,Vec3,Vec4,Text,camera,scene,color,Mesh,lerp
from ursina.shaders import unlit_shader
from polar_title import PolarTitle,ice_shelf
from interior import Batch
from reflections import REFLECTIONS,Pass
from polar_light import veil
import second_light as fx

def ease(t):
    t=max(0.,min(t,1.))
    return t*t*(3.-2.*t)

def box(g,parent,xyz,dim,rgb,kind=None):
    e=g['Prop'](parent=parent,model='cube',position=xyz,scale=dim,color=color.rgb32(*rgb),
                shader=g['world_shader'] if kind else unlit_shader)
    if kind:g['surface'](e,kind)
    return e

from airborne import drift

class Bed:
    def __init__(self,g):
        self.g=g
        world=g['world']; make=g['Prop']
        drift(g,(0,.48,.23),(1.85,.74,1.72,.009),(.69,.82,1.),.27,106)
        camera.position=(0,1.06,-.66);camera.rotation=(55,0,0);camera.fov=61
        g['night']=True
        scene.set_shader_input('mist_color',Vec4(.03,.05,.08,0))
        box(g,world,(-.57,-.197,.0),(1.34,.32,2.1),(147,153,191),'cloth')
        box(g,world,(-.5,-.07,-.62),(1.2,.16,.84),(96,108,153),'cloth')
        box(g,world,(.45,-.15,.04),(.66,.3,1.27),(139,116,95),'oak')
        box(g,world,(.45,-.032,-.48),(.63,.08,.025),(184,144,98),'oak')
        box(g,world,(0,.25,.72),(3,1.42,.09),(83,110,139),'wall')
        # Lofted, pinched pillow with a continuous stitched edge.
        self.pillow=make(parent=world,position=(-.315,.042,.17),rotation_y=-7)
        pts=[];uv=[];tri=[]
        for side in (-1,1):
            for i in range(33):
                for j in range(25):
                    x=i/16-1;z=j/12-1
                    loft=max(0.,(1-x*x)*(1-z*z))**.45
                    seam=.008*sin(37*x+8*z)*abs(z)**4+.004*sin(49*z)*abs(x)**3
                    pts.append((x*(.37-.023*z*z),loft*(side*.112+.038+seam)+.006*side,z*(.305-.02*x*x)))
                    uv.append(((1+x)*.5,(1+z)*.5))
                    if i and j:
                        k=len(pts)-1;tri.extend(((k,k-1,k-25),(k-25,k-1,k-26)))
        cloth=make(parent=self.pillow,model=Mesh(vertices=pts,triangles=tri,uvs=uv),
                   shader=g['world_shader'],color=color.rgb32(207,225,242),double_sided=True)
        g['surface'](cloth,'cloth')
        self.phone=make(parent=world,position=(.35,.026,.01),rotation=(90,7,0))
        box(g,self.phone,(0,0,.005),(.207,.408,.023),(138,157,175),'steel')
        box(g,self.phone,(0,0,-.009),(.202,.401,.009),(7,12,18))
        box(g,self.phone,(0,0,-.015),(.188,.369,.006),(13,46,61))
        for j in range(19):
            box(g,self.phone,(-.087+.0097*j,-.11,-.019),(.003,.024+.039*cos(.61*j)**4,.002),(53,149,154))
        box(g,self.phone,(0,.164,-.02),(.054,.007,.004),(2,8,14))
        self.time=Text(parent=self.phone,origin=(0,0),y=.073,z=-.027,text='02:17',scale=2.53,color=color.rgb32(211,239,245))
        self.percent=Text(parent=self.phone,origin=(0,0),y=-.021,z=-.027,text='10 %',scale=1.7,color=color.rgb32(255,184,108))
        self.wire=make(parent=world)
        batch=Batch(self.wire)
        batch.cable([(.325,.024,-.19),(.309,.02,-.277),(.323,.013,-.32),(.372,.01,-.367),
                     (.63,.01,-.38),(.76,.009,-.354),(.81,-.03,-.33),(.81,-.56,-.3)],.007,(186,191,200))
        batch.box((.322,.024,-.21),(.035,.017,.044),(214,219,223),'steel')
        batch.build(g)
        for j in range(3):
            box(g,world,(.599,.009+j*.033,.39),(.266,.03,.377),[(120,72,61),(50,92,98),(162,143,96)][j],'cloth').rotation_y=j*6
        self.glow=veil(world,(.355,.035,.032),(.49,.69),(68,152,205,77),face=False,rotation=(90,0,0))
        for i in range(5):
            box(g,world,(-.59+i*.33,.3,.65),(.038,1.1,.052),(44,49,61),'oak')

    def move(self,t,plugged):
        u=ease(t/1.65)
        self.percent.text=f'{int(10+90*ease((t-1.4)/2.2))} %' if plugged else '10 %'
        self.wire.enabled=plugged
        self.pillow.y=.042+(.18*sin(pi*u) if plugged else 0.)
        self.phone.position=lerp(Vec3(.35,.026,.01),Vec3(-.276,-.009,.12) if plugged else Vec3(.474,.026,.047),u)
        self.phone.y+=sin(pi*u)*(.103 if plugged else .059)
        self.phone.rotation_y=7-14*u
        self.glow.position=self.phone.position+Vec3(0,.009,0)
        self.glow.enabled=not plugged or u<.57
        if plugged:
            self.wire.x=-.61*u
            self.wire.z=.101*u
            self.wire.scale_x=1.+u*.71
            self.wire.x-=.225*u
            self.wire.y=.025*sin(pi*u)
        camera.x=-.22*u if plugged else .083*u
        camera.rotation_z=-7*u

def pup(g,root):
    actor=PolarTitle.__new__(PolarTitle)
    actor.stage=g['Prop'](parent=root)
    actor.build_pup()
    return actor

def wreck(g):
    w=g['world'];rng=Random(319)
    for name in ('tv','picture','picture_insert','frame','pendant','hand','shadow','curtain','reflection','towel','chain','hook'):
        g['horror'][name].enabled=False
    for e in (g['letter'],g['knife'],g['bedside_clock'],g['apartment_details'].mobile,*g['apartment_details'].curtains):
        e.enabled=False
    g['apartment_details'].keys.y=.14
    g['apartment_details'].keys.rotation_z=82
    for x,z in [(-7,6.8),(0,7.82),(7,7.82)]:
        box(g,w,(x,1.95,z-.071),(1.35,.99,.01),(147,174,184))
        veil(w,(x,1.9,z-.1),(2.87,2.3),(135,196,236,119))
        for i in range(7):
            c=box(g,w,(x+rng.uniform(-.63,.63),2.28,z-.103),(.08,rng.uniform(.18,.58),.015),(42,47,52),'char')
            c.rotation_z=rng.uniform(-27,27)
    junk=Batch(w)
    for x,z in [(-9,4.4),(4.4,6.49),(1.,5.82),(3.,4.),(5.2,-1.1)]:
        for j in range(44):
            xx=x+rng.uniform(-1.04,1.04);zz=z+rng.uniform(-.59,.59)
            junk.box((xx,rng.uniform(.015,.046),zz),(rng.uniform(.05,.44),.042,rng.uniform(.03,.12)),
                     (93,81,62),'char',rng.uniform(-9,9))
        frame=box(g,w,(x,.079,z),(.842,1.01,.058),(95,66,53),'char')
        frame.rotation=(88,rng.uniform(-45,45),0)
        box(g,frame,(0,0,-.51),(.87,.91,.013),(41,37,40),'cloth')
    for i in range(17):
        junk.box((rng.uniform(-1,8),2.39,rng.uniform(.4,7.7)),(.115,.22,1.21),(93,87,70),'char',rng.uniform(-19,19))
    for i in range(5):
        junk.cable([(1.3+i*.15,2.46,4.4),(1.38+i*.18,2.05,4.5),(1.53+i*.16,1.88+.088*i,4.9),
             (2.8,2.4,5.4+i*.13)],.018)
    junk.build(g)
    # The sole surviving high ledge is braced against the back wall.
    box(g,w,(4.14,1.82,7.49),(2.12,.082,.617),(121,94,74),'oak')
    for x in (3.2,5.08):
        box(g,w,(x,1.69,7.6),(.1,.25,.32),(92,76,70),'steel')
    item=pup(g,w)
    item.stage.position=(4.12,1.87,7.37)
    item.stage.scale=(.55,.33,.55)
    for node in item.stage.children:
        def inlay(e):
            if e.model:e.shader=fx.stone
            for child in e.children:inlay(child)
        inlay(node)
    for sign in (-1,1):
        g['Prop'](parent=item.head,position=(sign*.238,.061,-.378),model='sphere',
                  scale=(.119,.15,.067),color=color.rgb32(255,24,58),shader=fx.gem)
    for i in range(7):
        angle=i*pi*2/7
        c=box(g,item.pup,(.33*sin(angle),.51+.30*cos(angle),-.254),(.087,.093,.067),(223,9,36))
        c.rotation_z=angle*57
    veil(w,(4.08,2.03,7.23),(.96,.78),(255,21,36,37))
    g['weather'].mesh.setInstanceCount(810)
    return item

def boat(g,parent):
    vs=[];cs=[]
    for k in (-1,1):
        a=(-.53,.24,0);b=(.53,.24,0);c=(-.28,0,k*.141);d=(.28,0,k*.141)
        e=(0,.173,k*.19);f=(0,.52,0)
        for tri,tint in [((c,d,e),(171,141,97)),((c,e,a),(243,222,175)),((e,d,b),(220,193,147)),
                         ((a,b,e),(196,152,108)),((c,d,f),(252,238,202))]:
            vs.extend(tri);cs.extend([color.rgb32(*tint)]*3)
    return g['Prop'](parent=parent,model=Mesh(vertices=vs,colors=cs),double_sided=True,shader=unlit_shader)

class Shore:
    def __init__(self,g):
        self.g=g;w=g['world'];rng=Random(11)
        camera.position=(0,1.02,-4.45);camera.rotation=(6,0,0);camera.fov=63
        w.set_shader_input('lateral',-.48)
        sky=g['Prop'](parent=w,model='quad',z=42,scale=(130,100),shader=fx.dawn,double_sided=True)
        drift(g,(0,1.58,6),(12,3.1,13,.042),(1.,.88,.72),-.76,478)
        self.floe=ice_shelf(w,-.48,.063,.58,1.09,.91,rng)
        for i in range(28):
            ice_shelf(w,(-1 if i%2 else 1)*rng.uniform(2.7,16),.01,rng.uniform(4,28),
                      rng.uniform(.4,1.8),rng.uniform(.35,1.3),rng)
        self.actor=pup(g,w)
        self.actor.stage.position=(-.43,.083,.52);self.actor.stage.scale=.79
        self.paper=boat(g,w);self.paper.scale=.52
        self.sea=g['Prop'](parent=w,model='quad',position=(0,0,11),rotation_x=90,scale=(90,69),
                           shader=fx.tide,double_sided=True)
        self.sea.hide(REFLECTIONS);self.sea.set_shader_input('wake',Vec3(0,0,0))
        self.sea.set_shader_input('film',g['texload']('assets/surfaces/ice_normal_512.jpg'))
        self.mirror=Pass(g,'dawn_water',(352,608,896)[g['lighting'].level-1])
        self.sea.set_shader_input('reflected',self.mirror.image)
        self.tick(0.,0.)

    def tick(self,t,depart,route=None):
        d=ease(depart/7.)
        p=self.actor
        p.stage.y=.082+.015*sin(1.3*t)-.22*ease(depart/2)
        p.stage.x=-.43+1.25*ease(depart/1.9)+1.04*d
        p.stage.z=.52+7*d
        p.pup.rotation_y=-28-136*ease(depart/2.7)
        p.head.rotation_z=5*sin(t*1.3)
        for i,e in enumerate(p.eyes):e.scale_y=1.-.93*max(0.,1.-abs((t%4)-2)*9)
        for i,e in enumerate(p.flippers):e.rotation_x=12*sin(4*t+i)
        self.floe.y=.063+.015*sin(1.3*t)
        self.paper.position=(.48+d*.84,.015+.017*sin(2*t),-.39+8.89*d)
        self.paper.rotation=(4*sin(t),-19+23*d,4*cos(t*2))
        camera.y=1.02-.46*d
        camera.rotation_x=6.-10*d
        app=self.g['app']
        if route:
            camera.position=(route.x*.36,1.4,route.z-4.2)
            camera.rotation_x=10
        self.mirror.capture(app,Vec3(0,1,0),self.sea.getPos(app.render))
        self.sea.set_shader_input('capture_mvp',self.sea.model.getMat(app.cam)*app.cam.node().getLens().getProjectionMat())

    def close(self):
        self.mirror.close(self.g['app'])

