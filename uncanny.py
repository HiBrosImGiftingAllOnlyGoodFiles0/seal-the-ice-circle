# Adapted from the author's 0.1.9 Uncanny Home apartment.
import math,random
from ursina import Mesh,Text,color
from ursina.shaders import unlit_shader

def restore(g):
    Entity=g['Prop'];world=g['world'];geometry=g['geometry'];texload=g['texload']
    P='assets/archive019/ps1/';B='assets/archive019/furniture/'
    BATH_POS=(9,0,-3.8);DOOR_POS=(5,0,-7.8);horror={}
    def dim(tint):return tuple(int(v*.63) for v in tint)
    def block(pos,scale,tint=(65,65,65),tex=None):
        e=Entity(parent=world,model='cube',position=pos,scale=scale,color=color.rgb32(*dim(tint)),collider='box')
        if tex: e.model.setTexture(texload(tex), 10)
        e.shader = unlit_shader
        return e
    def model(name,pos,scale=1,rot=0,tint=(150,150,150)):
        root=Entity(parent=world,position=pos,scale=scale,rotation_y=rot)
        for vertices,uvs,mat in geometry(name):
            rgb=mat.get('rgb',(1,1,1)); e=Entity(parent=root,model=Mesh(vertices=vertices,uvs=uvs,mode='triangle'),color=color.rgb32(*(int(max(0,min(255,dim(tint)[i]*rgb[i]))) for i in range(3))),double_sided=True)
            e.shader = unlit_shader
            if 'tex' in mat: e.model.setTexture(texload(mat['tex']), 10)
        return root
    def prop(name,pos,scale=1,rot=0):return model(P+name+'.obj',pos,scale,rot)
    def furnish():
        # Low-poly furniture, kept against walls to leave the route open.
        wood=(82,82,82); metal=(105,105,105); ceramic=(155,155,155)
        def part(pos,size,tint=wood,solid=False):
            e=Entity(parent=world,model='cube',position=pos,scale=size,color=color.rgb32(*dim(tint)),shader=unlit_shader)
            if solid: e.collider='box'
            return e
        def table(x,z,w,d,h=.75):
            part((x,h,z),(w,.12,d),wood,True)
            for a in (-1,1):
                for b in (-1,1): part((x+a*(w/2-.09),h/2,z+b*(d/2-.09)),(.12,h,.12),(59,59,59))
        def chair(x,z):
            table(x,z,.48,.48,.43); part((x,.75,z+.19),(.48,.65,.09),wood)
        def window(x,z,w=1.7):
            # Inset-looking dark night glazing, no exterior light.
            part((x,2,z),(w,1.1,.035),(0,0,0))
            for dx in (-w/2,0,w/2): part((x+dx,2,z-.025),(.055,1.16,.05),metal)
            for dy in (-.55,0,.55): part((x,2+dy,z-.025),(w,.055,.05),metal)
            part((x,1.42,z-.09),(w+.15,.08,.23),wood)
        window(-7,6.88); window(0,7.88,2); window(7,7.88,1.4)
        # Bedroom: wardrobe, bedside cabinet and elevated old CRT TV.
        part((-10.45,1.05,2.1),(.8,2.1,1.5),wood,True)
        part((-10.02,1.05,2.1),(.035,1.95,.025),(40,40,40))
        for x,tilt in [(-10.0,-5),(-7.5,5)]:
            cabinet=part((x,.32,6.0),(.65,.64,.65),wood,True); cabinet.rotation_z=tilt
        part((-10,.73,6),(.34,.18,.22),(55,55,55))
        bedside_clock=Text(parent=world,text='2:17',position=(-10,.75,5.875),scale=3,color=color.rgb32(125,125,125),origin=(0,0),double_sided=True)
        part((-7.5,.83,6),(.07,.38,.07),metal).rotation_z=12
        part((-7.46,1.04,6),(.34,.22,.34),(70,70,70)).rotation_z=18
        # Raised CRT in the nook just beyond the bedroom passage.
        part((-.9,1.95,7.35),(.95,.68,.65),(75,75,75),True)
        part((-.98,1.98,6.99),(.68,.48,.04),(10,10,10))
        for i in range(5): part((-.53,1.77+i*.065,6.98),(.07,.025,.025),metal)
        table(-.9,7.2,.8,.55,.55)
        letter=part((-.9,.625,7.2),(.24,.012,.32),(170,160,145)); letter.rotation_y=18
        part((1.4,.28,6.9),(2.0,.56,.78),wood,True)
        part((1.4,.73,7.22),(2,.65,.2),(69,69,69))
        table(3.4,4.6,1.5,.85,.75)
        chair(3.4,5.45)
        knife=Entity(parent=world,position=(6.3,.84,4.5),rotation_y=-90)
        blade=Entity(parent=knife,model=Mesh(vertices=[(-.04,0,0),(.04,0,0),(.025,0,.30),(-.04,0,0),(.025,0,.30),(0,0,.36)],mode='triangle'),color=color.rgb32(125,125,125),shader=unlit_shader,double_sided=True)
        glint=Entity(parent=knife,model='cube',position=(0,.006,.12),scale=(.012,.006,.22),color=color.rgb32(205,205,205),shader=unlit_shader,enabled=False)
        Entity(parent=knife,model='cube',position=(0,0,-.22),scale=(.07,.045,.16),color=color.rgb32(35,35,35),shader=unlit_shader)
        # Kitchen worktops along east wall and dining nook.
        table(6.3,4.5,1.25,.75); chair(6.3,5.35)
        part((8.35,.48,2.2),(.85,.96,.85),metal,True)
        for dx in (-.2,.2):
            for dz in (-.2,.2): part((8.35+dx,.98,2.2+dz),(.23,.025,.23),(35,35,35))
        part((8.35,.48,3.3),(.85,.96,.85),wood,True)
        part((8.35,.98,3.3),(.65,.05,.52),metal)
        part((8.65,1.12,3.3),(.08,.25,.08),metal)
        # Bathroom fixtures at the far wall, away from doorway and bath.
        part((10.45,.28,-5.35),(.48,.56,.65),ceramic,True)
        part((10.45,.72,-5.68),(.48,.55,.25),ceramic)
        part((7.55,.43,-5.45),(.65,.86,.65),metal,True)
        part((7.55,.45,-5.10),(.42,.42,.04),(45,45,45))
        part((10.45,.65,-2.65),(.55,.75,.5),ceramic,True)
        part((10.45,1.07,-2.65),(.65,.12,.6),ceramic)
        part((10.45,1.75,-2.13),(.65,.8,.035),(90,90,90))
        # Entrance coat hooks and mat.
        part((3.15,1.75,-6.1),(.12,.25,1.1),wood)
        for z in (-6.45,-6.1,-5.75): part((3.29,1.75,z),(.22,.07,.07),metal)
        part((5,.015,-7.15),(1.3,.025,.65),(42,42,42))

        # Small props, all grayscale, with hand-built flat polygon silhouettes.
        def roundprop(pos, size, tint, sides=8, top=True):
            vs=[]; cs=[]
            for i in range(sides):
                a=i*math.tau/sides; b=(i+1)*math.tau/sides
                u=(math.cos(a)*.5,-.5,math.sin(a)*.5); v=(math.cos(b)*.5,-.5,math.sin(b)*.5)
                w=(v[0],.5,v[2]); q=(u[0],.5,u[2])
                vs.extend((u,v,w,u,w,q)); c=color.rgb32(*dim(tuple(int(x*(.65+.35*abs(math.cos(a)))) for x in tint))); cs.extend([c]*6)
                if top: vs.extend(((0,.5,0),q,w)); cs.extend([color.rgb32(*dim(tint))]*3)
            return Entity(parent=world,model=Mesh(vertices=vs,colors=cs,mode='triangle'),position=pos,scale=size,shader=unlit_shader,double_sided=True)
        # Curtains, wall trim, framed pictures and radiator.
        for x,z,w in [(-7,6.88,1.7),(0,7.88,2),(7,7.88,1.4)]:
            part((x,2.64,z-.15),(w+.35,.045,.045),metal)
            for sign in (-1,1):
                for j in range(4): part((x+sign*(w*.5-.05-j*.085),1.99,z-.14),(.095,1.23,.09),(65+j*5,)*3)
            for j in range(9): part((x+(j-4)*.13,.64,z-.16),(.10,.58,.18),(100,100,100))
        for x in (-1.1,3.2):
            part((x,1.95,7.86),(.66,.49,.045),(85,85,85)); part((x,1.95,7.83),(.54,.37,.035),(42,42,42))
        # Kitchen crockery, kettle, handles and tiled backsplash.
        for z in (2.2,3.3):
            part((7.90,.72,z),(.04,.06,.40),(35,35,35))
            for j in range(4): part((8.87,1.24+j*.18,z),(.035,.16,.80),(91+j*4,)*3)
        roundprop((8.35,1.10,2.2),(.28,.22,.28),(110,110,110)); roundprop((8.35,1.23,2.2),(.15,.045,.15),(40,40,40))
        roundprop((4.6,.035,3.8),(.30,.035,.30),(145,145,145),10)
        part((3.9,.04,5.8),(.18,.035,.24),(80,80,80)).rotation_y=38
        # Bathroom supplies and low-poly washer door.
        for i in range(3): roundprop((10.42+i*.13,1.22,-2.65),(.09,.18+i*.035,.09),(130-i*18,)*3)
        for i in range(10):
            a=i*math.tau/10; q=part((7.55+math.cos(a)*.23,.45+math.sin(a)*.23,-5.07),(.12,.055,.045),metal); q.rotation_z=math.degrees(a)+90
        part((10.75,1.48,-4.9),(.07,.08,.65),metal); part((10.65,1.19,-4.9),(.09,.54,.48),(92,92,92))
        # Shoes and coat silhouette by entrance, no extra collision obstacles.
        for z in (-6.45,-6.12): part((3.45,.09,z),(.43,.18,.23),(39,39,39))
        part((3.30,1.34,-6.1),(.20,.78,.54),(48,48,48))
    def horror_home():
        def obj(key,pos,size,gray=70,rot=0):
            e=Entity(parent=world,model='cube',position=pos,scale=size,rotation_y=rot,color=color.rgb32(*dim((gray,)*3)),shader=unlit_shader)
            if key: horror[key]=e
            return e
        rng=random.Random(190)
        # 1-5: skirting, ceiling trim, door frames, thresholds, cracked plaster.
        for x0,x1,z0,z1 in [(-11,-5,1,7),(-2,9,0,8),(7,11,-6,-2)]:
            for z in (z0+.12,z1-.12):
                for y in (.09,2.93): obj(None,((x0+x1)/2,y,z),(x1-x0,.07,.045),48)
        for x,z in [(-5,4),(-2,4),(7,-4)]:
            for dz in (-.96,.96):obj(None,(x,1.15,z+dz),(.25,2.3,.09),85)
            obj(None,(x,2.32,z),(.25,.09,2),85); obj(None,(x,.015,z),(.35,.025,1.8),75)
        for i in range(18):obj(None,(rng.uniform(-10.7,-5.3),rng.uniform(.4,2.8),6.88),(.018,rng.uniform(.05,.3),.012),35,rng.randrange(20))
        # 6-15: abandoned objects, switch, sockets, cable, loose drawer, picture.
        for i in range(5):obj(None,(2.6+i*.24,.025,3.5+rng.random()*.5),(.16,.025,.12),95,rng.randrange(360))
        obj('switch',(-4.88,1.35,2.7),(.035,.16,.12),110)
        obj(None,(-4.85,1.35,2.7),(.025,.06,.045),48)
        obj(None,(.3,.28,7.86),(.14,.12,.025),95)
        obj(None,(-.4,.28,7.85),(.012,.5,.012),30)
        obj('drawer',(-10.0,.35,5.63),(.54,.16,.13),80)
        obj('picture',(4.5,2,7.85),(.48,.6,.04),95).rotation_z=8
        obj(None,(4.5,2,7.82),(.35,.47,.025),25).rotation_z=8
        obj('paper',(3.1,.83,4.6),(.27,.012,.19),145,21)
        obj('cup',(3.7,.88,4.6),(.12,.13,.12),95)
        obj('plate',(4.1,.025,4.1),(.29,.035,.29),140,18)
        # 16-20: TV static, shadow, clock hand, window reflection, hanging thread.
        obj('tv',(-.98,1.98,6.965),(.66,.46,.01),20)
        obj('shadow',(8.86,1.25,6.4),(.02,2.2,.48),8)
        obj('hand',(2.2,2.35,7.85),(.025,.22,.025),110)
        obj('reflection',(0,2,7.81),(.025,.8,.01),20)
        obj('thread',(-.55,1.35,7.1),(.012,.65,.012),45)
        # 21-25: bath drip, door chain, crooked tile, floor scuffs, breathing haze.
        obj('drip',(8.65,1.05,-3.8),(.025,.045,.025),125)
        obj('chain',(5.35,1.6,-7.65),(.025,.27,.025),100)
        obj('tile',(8.87,1.4,3.3),(.04,.15,.15),105).rotation_x=12
        for i in range(22):obj(None,(rng.uniform(-1.7,8.7),.009,rng.uniform(.3,7.6)),(.025,.008,rng.uniform(.05,.24)),35,rng.randrange(360))
        horror['time']=0.0
    def room(x0,x1,z0,z1):
        x=(x0+x1)/2; z=(z0+z1)/2
        block((x,-.15,z),(x1-x0,.3,z1-z0),(65,65,65),P+'floor.png')
        block((x,3.15,z),(x1-x0,.2,z1-z0),(47,47,47))
    def wx(x,z0,z1):
        block((x,1.5,(z0+z1)/2),(.2,3,z1-z0),(68,68,68),P+'wall.png')
    def wz(z,x0,x1):
        block(((x0+x1)/2,1.5,z),(x1-x0,3,.2),(68,68,68),P+'wall.png')
    room(-11,-5,1,7); room(-5,-2,3,5); room(-2,9,0,8)
    room(3,7,-8,0); room(7,11,-6,-2)
    # Continuous lintels above every intentional doorway.
    for x,z,w,axis in [(-5,4,2,0),(-2,4,2,0),(7,-4,2,0),(5,0,4,1)]:
        block((x,2.75,z),(w,.5,.2) if axis else (.2,.5,w),(68,68,68),P+'wall.png')
    # Bedroom and connecting passage, with open doorways.
    wx(-11,1,7); wz(1,-11,-5); wz(7,-11,-5)
    wx(-5,1,3); wx(-5,5,7); wz(3,-5,-2); wz(5,-5,-2)
    # Kitchen, with openings toward bedroom and entrance hall.
    wx(-2,0,3); wx(-2,5,8); wx(9,0,8); wz(8,-2,9)
    wz(0,-2,3); wz(0,7,9)
    # Hall and bathroom, connected through a two-unit opening.
    wx(3,-8,0); wx(7,-8,-5); wx(7,-3,0); wz(-8,3,7)
    wx(11,-6,-2); wz(-6,7,11); wz(-2,7,11)
    prop('bed',(-8.8,0,5.4),1,90);  prop('kitchen_cabinets',(8.1,0,5.5),1,90); prop('fridge',(8,0,.85),1,90)
    prop('door',DOOR_POS); model(B+'bath.obj',BATH_POS,1,0,(125,125,125))
    furnish();horror_home()
    seal=model('assets/archive019/animals/Cute-Seal.obj',(6.2,0,2.3),1,0,(230,230,230))
    return horror,seal
