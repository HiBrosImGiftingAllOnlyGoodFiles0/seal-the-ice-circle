"""Rigid coloured geometry is grouped by material. Dynamic parts stay separate."""
import math
from collections import defaultdict
from ursina import Entity, Mesh, Vec3, color
from ursina.collider import BoxCollider
from ursina.shaders import unlit_shader
from world_atmosphere import world_shader

class Batch:
    def __init__(self,parent):
        self.parent=parent
        self.buffers=defaultdict(lambda:([],[],[]))

    def box(self,pos,size,tint=(216,210,192),finish='',angle=0,yaw=0):
        x,y,z=pos; w,h,d=size
        verts,uv,colors=self.buffers[finish]
        a=math.radians(angle)
        points=[(x+i*w/2*math.cos(a)-j*h/2*math.sin(a),y+j*h/2*math.cos(a)+i*w/2*math.sin(a),z+k*d/2)
                for k in (-1,1) for j in (-1,1) for i in (-1,1)]
        if yaw:
            co,si=math.cos(math.radians(yaw)),math.sin(math.radians(yaw))
            points=[(x+(px-x)*co+(pz-z)*si,py,z+(pz-z)*co-(px-x)*si) for px,py,pz in points]
        for face,u,v,shade in [((0,1,3,2),w,h,1),((5,4,6,7),w,h,.89),((4,0,2,6),d,h,.86),
                               ((1,5,7,3),d,h,.87),((2,3,7,6),w,d,1.07),((4,5,1,0),w,d,.64)]:
            k=.62 if finish=='oak' else 1
            corners=((0,0),(u*k,0),(u*k,v*k),(0,v*k))
            c=color.rgb32(*(min(255,int(s*shade)) for s in tint))
            for i in (0,1,2,0,2,3):
                verts.append(points[face[i]]);uv.append(corners[i]);colors.append(c)

    def cable(self,points,r=.016,tint=(32,32,38)):
        verts,uv,colors=self.buffers['']
        for start,end in zip(points,points[1:]):
            a,b=Vec3(*start),Vec3(*end)
            axis=(b-a).normalized()
            u=axis.cross(Vec3(0,1,0) if abs(axis.y)<.95 else Vec3(1,0,0)).normalized()*r
            v=axis.cross(u)
            ring=[u*math.cos(i*math.pi/4)+v*math.sin(i*math.pi/4) for i in range(9)]
            for i in range(8):
                c=color.rgb32(*(int(k*(.84+.16*math.cos(i*.785))) for k in tint))
                p,q=ring[i:i+2]
                verts.extend((a+p,a+q,b+p,b+p,a+q,b+q));colors.extend([c]*6);uv.extend([(0,0)]*6)

    def build(self,g):
        for kind,(v,uv,c) in self.buffers.items():
            e=Entity(parent=self.parent,add_to_scene_entities=False,model=Mesh(vertices=v,uvs=uv,colors=c),
                     double_sided=True,shader=world_shader)
            if kind:g['surface'](e,kind)

def device(g,key,pos,dimensions):
    e=Entity(parent=g['world'],position=pos,add_to_scene_entities=False)
    e.collider=BoxCollider(e,center=Vec3(0,dimensions[1]/2,0),size=Vec3(*dimensions))
    g[key]=e
    return e

def appliances(g):
    black=(33,38,46);gold=(198,140,71); ivory=(202,211,210)
    tv=device(g,'tv_set',(-.9,0,.66),(1.81,1.54,.85))
    tv.rotation_y=180
    group=Batch(tv);b=group.box
    b((0,.29,0),(1.8,.58,.87),(162,128,106),'oak')
    for x in (-.59,0,.59):
        b((x,.29,-.448),(.566,.48,.04),(184,143,109),'oak')
        b((x,.36,-.489),(.21,.038,.046),gold,'steel')
    b((0,.601,0),(1.88,.044,.93),(200,189,177),'oak')
    if g['collapse']:
        group.build(g)
        tv=g['crt_body']=g['Prop'](parent=tv)
        group=Batch(tv);b=group.box
    for x in (-.51,.51):b((x,.67,.055),(.17,.094,.42),black)
    b((0,1.104,.05),(1.52,.81,.57),(151,107,94),'oak')
    b((0,1.104,-.249),(1.444,.756,.048),ivory,'steel')
    b((-.132,1.11,-.277),(1.09,.698,.046),black)
    for y in (1.187,1.36):
        b((.55,y,-.302),(.14,.13,.08),black)
        b((.55,y,-.351),(.021,.091,.014),gold,'',23)
    for j in range(9):b((.55,.8+j*.032,-.276),(.21,.016,.015),black)
    for i in range(2):
        a=1 if i else -1
        group.cable([(a*.095,1.48,.18),(a*.45,2.02,.21)],.011)
    group.build(g)
    display=Entity(parent=tv,model='quad',scale=(1.011,.61),position=(-.132,1.11,-.304),shader=unlit_shader,double_sided=True,add_to_scene_entities=False)
    g['apply_tex'](display,'assets/surfaces/signal.png')
    g['horror']['tv']=display
    fridge=device(g,'fridge_set',(8.14,0,.93),(1.02,2.01,1.18))
    if g['collapse']:
        from collapse import cold_store
        cold_store(g,fridge)
        return
    group=Batch(fridge);b=group.box
    b((0,.095,0),(.89,.19,1.07),black)
    b((.03,1.04,0),(.88,1.87,1.1),ivory,'steel')
    for y,h in ((.735,1.15),(1.652,.647)):
        b((-.432,y,0),(.052,h,1.085),black)
        b((-.504,y,0),(.098,h-.035,1.058),(163,204,190),'steel')
        b((-.64,y,.35),(.063,.52*h,.06),gold,'steel')
        for a in (-1,1):b((-.592,y+a*.238*h,.35),(.11,.041,.06),black)
    for i in range(10):b((-.46,.095,-.42+i*.09),(.03,.068,.036),ivory)
    b((-.561,1.08,-.104),(.019,.271,.275),(229,218,183))
    b((-.581,1.182,-.1),(.038,.073,.076),(214,61,34))
    b((-.573,1.712,-.12),(.025,.104,.405),black)
    for j in range(6):b((-.59,1.71,-.26+j*.058),(.018,.043,.029),gold)
    group.build(g)

def dress(g):
    from rain_glass import rain_glass
    world=g['world'];group=Batch(world);b=group.box
    oak=(207,178,147);dark=(143,111,91);cream=(205,193,158);iron=(42,52,68)
    covers=[(161,69,50),(71,118,121),(189,163,94),(49,67,97),(119,77,60)]
    def books(x,y,z,n):
        if g['collapse'] and x>0:return
        for i in range(n):
            h=.24+.107*math.sin(2.25*i)**2
            b((x+.085*i,y+h/2,z),(.077,h,.22),covers[i%5])
            b((x+.085*i,y+h-.061,z-.112),(.071,.014,.01),cream)
    # Sideboard, recessed kitchen cupboards and a reading corner.
    for x,z,w,h in [(4.21,7.5,2.57,.91),(.91,.55,2.54,.81),(-7.12,1.46,2.67,.78)]:
        side=1 if z<2 else -1
        b((x,h/2,z),(w,h,.66),dark,'oak')
        b((x,h,z),(w+.08,.065,.72),oak,'oak')
        for i in range(3):
            xx=x+(i-1)*w/3
            b((xx,h*.52,z+side*.345),(w/3-.047,h*.8,.047),oak,'oak')
            b((xx,h*.73,z+side*.392),(.21,.036,.045),cream,'steel')
        if side<0:books(x-.98,h+.04,z,13)
        else:
            for i in range(5):b((x+.12,h+.07+i*.063,z+.04),(.51,.055,.27),covers[i])
        # Match the height of the collision envelope to the cabinet.
        e=Entity(parent=world,position=(x,h/2,z),scale=(w,h,.67),add_to_scene_entities=False)
        e.collider=BoxCollider(e,center=Vec3(0,0,0),size=Vec3(1,1,1))
    for x,y,z in [] if g['ruined'] else [(-9.1,1.58,6.62),(4.07,1.76,7.68)]:
        b((x,y,z),(2.13,.056,.41),oak,'oak')
        books(x-.87,y+.031,z,9)
        for k in [-.82,.82]:b((x+k,y-.097,z+.137),(.047,.182,.077),iron)
        b((x+.53,y+.202,z),(.72,.333,.26),iron)
        for k in range(7):b((x+.32+k*.071,y+.17,z-.14),(.03,.169,.012),cream)
    for j in range(4):
        z=2.02+j*.61
        b((8.64,1.982,z),(.45,.75,.586),oak,'oak')
        b((8.393,1.98,z),(.06,.69,.54),dark,'oak')
        b((8.329,1.83,z+.16),(.061,.196,.042),cream,'steel')
    b((6.53,.35,-6.62),(.52,.7,1.81),oak,'oak')
    for j in range(3):
        b((6.25,.13+j*.22,-6.62),(.068,.199,1.74),dark,'oak')
        b((6.19,.13+j*.22,-6.62),(.071,.044,.31),cream)
    for i in range(7):
        b((7.5+i*.168,1.43,-5.727),(.112,.248,.12),covers[i%5])
        b((7.5+i*.168,1.58,-5.727),(.066,.058,.075),cream)
    b((8.01,1.275,-5.72),(1.42,.05,.28),oak,'oak')
    # Breaker box and bundled mains along the wall, dipping across the ceiling.
    b((6.78,1.72,-1.59),(.171,.7,.68),cream,'steel')
    b((6.682,1.68,-1.59),(.064,.51,.56),iron)
    for i in range(6):b((6.63,1.73,-1.79+i*.08),(.057,.19,.052),cream if i<5 else covers[0])
    for i in range(3):
        u=i*.064
        group.cable([(6.78,2.01,-1.59+u),(6.74,2.35,-1.59+u),(6.37,2.37,-1.62+u),(4.57,2.19,-1.92+u),(5.18,2.14,-2.63+u),(6.79,2.37,-4.29+u),(6.81,2.24,-5.25+u),(6.81,.32,-5.25+u)],.019,(50,36,28) if i else iron)
        group.cable([(8.21,1.04,1.04),(8.79,.29,1.39),(8.78,.173,1.6),(8.79,.17,4.35),(8.73,.375,4.56+u)],.018)
    group.cable([(-1.41,1.06,.41),(-1.83,.43,.32),(-1.82,.063,.23),(-1.73,.024,.19),(.23,.026,.19),(.3,.28,.17)],.019)
    group.cable([(-7.5,.81,6),(-7.84,.69,6.22),(-7.86,.26,6.48),(-8.06,.126,6.75),(-9,.35,6.8)],.015)
    # The same impossible doorway repeats behind each painted frame.
    for x,z in [] if g['ruined'] else [(2.52,7.79),(5.36,7.79),(-10.22,6.81)]:
        if g['collapse'] and x>0:continue
        b((x,1.72,z),(.924,1.16,.062),dark,'oak')
        for j in range(7):
            b((x+.03*math.sin(j),1.72,z-.046-j*.008),(.817-j*.1,1.043-j*.131,.01),iron if j%2 else (121,162,161))
        b((x,1.72,z-.11),(.041,.098,.012),cream)
    for x,y,z,w in [(-7,1.96,6.838,1.7),(0,1.96,7.838,2),(7,1.96,7.838,1.4)]:
        e=Entity(parent=world,model='quad',position=(x,y,z),scale=(w,1.018),shader=rain_glass,double_sided=True,add_to_scene_entities=False)
        e.set_shader_input('pane',float(x)/7.)
        g['apply_tex'](e,'assets/surfaces/rain.jpg')
        if g['ruined']:e.color=color.rgb32(201,202,191)
        b((x,y,z-.022),(.064,1.04,.04),cream,'oak')
        b((x,y+.19,z-.022),(w,.047,.04),cream,'oak')
    from keepsakes import home
    home(g,group)
    group.build(g)

