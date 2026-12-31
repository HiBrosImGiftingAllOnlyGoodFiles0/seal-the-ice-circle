"""The window unpins. After the walls fold the view follows the right palm."""
from math import sin,cos
from random import Random
from ursina import camera,Vec3,Text,color,Mesh,lerp
from ursina.shaders import unlit_shader
from night_scenes import ease
from second_light import voidsky, build_hand

def sheet(g):
    from rain_glass import rain_glass
    # A set of hinged vertical strips, textured with the same window view.
    root=g['Prop'](parent=g['world'],position=(7,1.98,7.64))
    pieces=[]
    for j in range(20):
        a=j/20;b=(j+1)/20
        mesh=Mesh(vertices=[(0,-.57,0),(.07,-.57,0),(.07,.57,0),(0,.57,0)],
                  triangles=[(0,1,2),(0,2,3)],uvs=[(a,0),(b,0),(b,1),(a,1)])
        e=g['Prop'](parent=root,model=mesh,x=(a-.5)*1.4,shader=rain_glass,double_sided=True)
        e.set_shader_input('pane',1.)
        g['apply_tex'](e,'assets/surfaces/rain.jpg')
        g['Prop'](parent=e,model='quad',position=(.035,0,.004),scale=(.071,1.14),
                  color=color.rgb32(232,219,179),double_sided=True,shader=unlit_shader)
        pieces.append(e)
    return root,pieces

class PaperFall:
    def __init__(self,g):
        self.g=g
        self.root,self.pieces=sheet(g)
        g['Prop'](parent=g['world'],position=(7,1.97,7.71),scale=(1.43,1.15,.009),model='cube',
                  color=color.rgb32(0,22,12),shader=unlit_shader)
        camera.position=(4.2,1.73,3.10)
        camera.rotation=(-8,0,0);camera.fov=70
        g['window'].color=color.rgb32(3,43,29)
        g['Prop'](parent=g['world'],model='quad',position=(1,-3,1),rotation_x=90,
                  scale=(42,42),shader=voidsky,double_sided=True)
        # Loose planes lift off the floor as its texture folds away.
        self.pages=[]
        rng=Random(97)
        for i in range(40):
            pos=Vec3(rng.uniform(-1.6,8.2),.013,rng.uniform(.51,7.2))
            p=g['Prop'](parent=g['world'],model='quad',position=pos,rotation_x=90,scale=(1.35,.95),
                        shader=g['world_shader'],double_sided=True,enabled=False)
            g['surface'](p,('boards','wall','cloth')[i%3])
            self.pages.append((p,pos))

    def update(self,t):
        u=ease((t-.55)/2.65)
        self.root.position=(7-.11*sin(t*3),1.98-1.78*u*u,7.64-1.13*u)
        self.root.rotation=(-245*u,8*sin(t)*u,-14*u)
        x=-.70;z=0.
        for i,e in enumerate(self.pieces):
            a=sin(i*.25-t*3.35)*.83*sin(3.14*u)
            e.position=(x,0,z);e.rotation_y=a*57.3
            x+=.07*cos(a);z-=.07*sin(a)
        camera.rotation_x=-8+69*u*u
        v=ease((t-3.35)/5.3)
        camera.position=(4.2-2.62*v,1.73+9.*v,3.10-1.3*v)
        camera.rotation_y=-97*v
        camera.rotation_x+=27*v
        camera.fov=70.+18*v
        for roof in self.g['ceilings']:roof.enabled=v<.026
        camera.rotation_z=17*sin(v*3.14)
        self.g['scene'].set_shader_input('fold',v)
        for i,(e,pos) in enumerate(self.pages):
            e.enabled=v>.002
            if e.enabled:
                e.position=pos+Vec3(v*sin(i),v*(i%7)*.68,v*cos(i))
                e.rotation=(90+v*i*11,34*v*i,19*v*i)

class Stream:
    def __init__(self,g):
        w=g['world'];rng=Random(217)
        from airborne import drift
        drift(g,(0,0,5),(12,8,10,.051),(.32,1.,.72),1.53,800)
        camera.position=(0,0,0);camera.rotation=(0,0,0);camera.fov=65
        g['Prop'](parent=w,model='quad',scale=(145,97),z=49,shader=voidsky,double_sided=True)
        self.words=[]
        lexicon=['02:17','10110010','if (awake)','x + 1 = x','return home;','a[i] = 0','8 * 8 = 64',
                 'y = sin(t)','void wake()','i++','// seal','0.00','A','Z','x','n','1','0','10 / 0',
                 '3.14159','217','404','W','6 * 6','(t > 0)','{ }','9 - 1 = 8','p.y += dt']
        for i in range(138):
            z=rng.uniform(2.4,36)
            x=rng.uniform(-.81,.81)*z;y=rng.uniform(-.52,.52)*z
            alpha=rng.uniform(.48,1.)
            text=Text(parent=w,text=rng.choice(lexicon),origin=(0,0),position=(x,y,z),
                      rotation=(rng.uniform(-8,8),rng.uniform(-27,27),rng.uniform(-11,11)),
                      color=color.rgb32(81,243,154),scale=rng.uniform(5.7,12.7),add_to_scene_entities=False)
            self.words.append((text,x,y,z,alpha))
        self.hand=build_hand(g,w)
        self.hand.enabled=False

    def update(self,t):
        for i,(e,x,y,z,a) in enumerate(self.words):
            d=(z-1.5*t)%37
            h=.9*d
            e.enabled=d>1.3
            if e.enabled:
                e.position=(x+.23*sin(t+i),(y-t*.69+h*.5)%h-h*.5,d)
                lum=a*min(1.,(37.-d)*.2)*min(1.,(d-1.3)*.8)
                e.color=color.rgb32(int(109*lum),int(233*lum+18),int(171*lum+12))
        wrist=self.hand
        wrist.enabled=t>2.
        if wrist.enabled:
            u=ease((t-2.)/3.5)
            push=ease((t-7.)/4.6)
            wrist.position=(.71-.69*u+.021*sin(t*1.54),-2.91+2.57*u+.028*cos(t),3.59-3.52*push)
            wrist.rotation=(6*sin(.85*t),-28+24*u+7*sin(.97*t),17-13*u)
            wrist.set_shader_input('loss',-0.15+1.53*ease((t-6.6)/5.3))

