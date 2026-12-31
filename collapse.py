"""One-shot breakdown of the living room. Local coordinates precede HOME_SCALE."""
from math import pi,sin,cos,exp
from random import Random
from ursina import Vec3,color,Text,lerp,Mesh
from ursina.shaders import unlit_shader
from interior import Batch
from polar_light import veil

def clip(x):return min(1.,max(0.,x))
def ease(x):
    x=clip(x)
    return x*x*(3-2*x)

def cold_store(g,f):
    f.collider=None
    group=Batch(f);b=group.box
    shell=(174,206,198)
    b((.405,1.,0),(.13,2.,1.12),shell,'steel')
    for z in (-.52,.52):b((0,1.,z),(.92,2.,.084),shell,'steel')
    for y in (.085,1.31,1.935):b((0,y,0),(.94,.13,1.05),shell,'steel')
    for y in (.49,.85,1.62):b((0,y,0),(.86,.033,1.02),(174,218,234),'steel')
    group.build(g)
    hinge=g['cold_door']=g['Prop'](parent=f,position=(-.49,0,.537))
    group=Batch(hinge);b=group.box
    for y,h in ((.686,1.22),(1.65,.66)):
        b((0,y,-.54),(.092,h,1.07),shell,'steel')
        b((-.081,y,-.91),(.079,h*.54,.062),(195,139,69),'steel')
        b((.064,y,-.54),(.06,h*.87,.95),(182,173,157))
    b((-.056,1.08,-.46),(.019,.27,.28),(239,222,177))
    b((-.07,1.18,-.46),(.02,.064,.07),(199,51,37))
    group.build(g)
    hinge.z=-.537
    hinge.scale_z=-1


class Collapse:
    def __init__(self,g):
        self.g=g;self.time=-8.;self.live=False;self.hall=None
        self.drops=[];self.wires=[];self.food=[]
        self.rng=r=Random(888)
        make=g['Prop'];w=g['world']
        for k in ('picture','picture_insert','frame','hand'):g['horror'][k].enabled=False
        g['letter'].enabled=False
        for i in range(21):
            shelf=i//5
            p=Vec3(-.22,.155+shelf*.364,-.375+.185*(i%5))
            obj=make(parent=g['fridge_set'],position=p)
            batch=Batch(obj)
            if i%4 in (0,1):
                fruit=make(parent=obj,model='sphere',scale=(.164,.15,.16),y=.079,
                    shader=g['world_shader'],color=color.rgb32(*[(255,49,12),(152,224,45)][i%4]))
                batch.box((0,.158,0),(.015,.046,.013),(90,55,24))
            elif i%4==2:
                batch.box((0,.134,0),(.137,.258,.129),(224,230,217))
                batch.box((0,.107,0),(.143,.123,.133),(52,137,241))
                batch.box((0,.273,0),(.056,.039,.056),(49,97,166))
            else:
                batch.box((0,.113,0),(.108,.22,.1),(228,131,31))
                batch.box((0,.236,0),(.056,.053,.05),(43,99,49))
                batch.box((0,.119,0),(.112,.09,.103),(240,221,157))
            batch.build(g)
            self.food.append((obj,Vec3(7.6,p.y,.93+p.z),Vec3(r.uniform(4.86,6.93),.083,r.uniform(.46,2.72)),1.38+r.random()*.48,r.uniform(.62,1.1)))
        for x,y,z,count in ((3.23,.95,7.5,13),(3.2,1.79,7.68,9)):
            for i in range(count):
                h=r.uniform(.225,.36)
                obj=make(parent=w,position=(x+.085*i,y+h/2,z))
                b=Batch(obj)
                b.box((0,0,0),(.076,h,.226),r.choice([(178,62,29),(173,128,76),(26,111,128),(90,62,48)]))
                b.box((0,0,-.116),(.072,.02,.009),(213,187,148))
                b.box((0,h*.5,0),(.061,.008,.192),(217,197,143))
                b.build(g)
                self.throw(obj,1.+.041*i+r.random()*.41,Vec3(x+i*.114+r.uniform(-.21,.21),.052,r.uniform(5.82,6.86)),Vec3(0,r.randrange(180),90))
        for i,x in enumerate((2.52,5.36,1.2,4.52,-1.1)):
            obj=make(parent=w,position=(x,1.88,7.76))
            b=Batch(obj)
            for j in range(6):
                b.box((0,0,-.009*j),(.768-.095*j,.941-.111*j,.05),(99,61,28) if not j else ((35,42,54) if j%2 else (161,132,89)))
            b.build(g)
            self.throw(obj,1.02+.22*i,Vec3(x,.095,6.11 if x>2 else 5.64),Vec3(-90,16*i-22,0))
        # Free ends swing around fixed ceiling anchors, outside the central path.
        for i,(x,z,length) in enumerate([(3.66,-.73,1.13),(6.24,-1.83,1.28),(3.91,-3.61,1.31),(6.0,-5.06,1.06)]):
            pivot=make(parent=w,position=(x,2.47,z))
            b=Batch(pivot)
            b.cable([(0,0,0),(.04,-.19,.01),(-.08,-.46,.04),(.015,-length+.14,0),(0,-length,0)],.031,(16,19,24))
            for sign in (-1,1):b.cable([(0,-length,0),(.061*sign,-length-.109,0)],.012,(229,118,41))
            b.build(g)
            tip=make(parent=pivot,y=-length-.107)
            veil(tip,(0,0,0),.65,(112,190,255,197))
            for a in range(4):
                v=[(-.069,0,0),(-.032,r.uniform(-.1,.09),.02),(.008,.01,0),(.028,-.05,.01),(.069,0,0)]
                make(parent=tip,model=Mesh(vertices=v,mode='line',thickness=1.6),shader=unlit_shader,color=color.rgb32(178,225,255),rotation_y=a*11)
            for j in range(11):
                make(parent=tip,model='cube',position=(r.uniform(-.14,.14),r.uniform(-.32,0),0),
                     scale=(.009,.042,.01),rotation_z=r.uniform(-40,40),color=color.rgb32(255,207,97),shader=unlit_shader)
            pivot.rotation_x=89
            self.wires.append((pivot,tip))
        from ember import Breaker
        self.breaker=Breaker(g)
        Text(parent=w,text='220 V',position=(6.53,1.95,-1.63),rotation_y=90,scale=3,origin=(0,0),double_sided=True,color=color.orange)
    def throw(self,obj,delay,dest,rotation):
        self.drops.append((obj,Vec3(obj.position),dest,delay,rotation))

    def update(self,dt):
        g=self.g;scale=g['HOME_SCALE'];x=g['player'].x/scale;z=g['player'].z/scale
        if not self.live:
            if x< -2.65:return
            self.live=True;self.time=0
        old=self.time;self.time+=dt;t=self.time
        if old<7.:
            for when,clipname in ((.21,'latch'),(1.04,'impact'),(1.68,'rustle'),(2.43,'impact'),(3.1,'ice_crack')):
                if old<when<=t:g['sound'](clipname)
            # The TV slides off the fixed stand, turns onto its glass and stops.
            tv=g['crt_body']
            u=clip((t-.19)/.9)
            angle=pi*.5*u*u
            tv.rotation_x=-90*u*u
            tv.z=-1.22*ease(u)+1.11*sin(angle)
            tv.y=.487*ease(u)+1.11*(1-cos(angle))-1.205*u*u
            g['horror']['tv'].color=color.rgb32(252,224,179) if t<.93 else color.rgb32(6,8,11)
            f=g['fridge_set'];door=g['cold_door']
            u=clip((t-1.44)/1.02)**2
            a=u*pi*.5
            f.rotation_x=90*u
            f.position=(8.14-.94*ease((t-1.1)/1.24),.564*sin(a),.93+.564*(1-cos(a)))
            door.rotation_y=-84*ease((t-.92)/.55)
            for e,start,dest,delay,duration in self.food:
                if t<delay:continue
                if e.parent!=g['world']:e.parent=g['world']
                k=clip((t-delay)/duration)
                e.position=lerp(start,dest,k)
                e.y+=4.905*duration*duration*k*(1-k)
                # Ballistic bounce with energy loss on each impact.
                age=t-delay-duration
                if age>=0:
                    speed=max(.45,(4.905*duration+(start.y-dest.y)/duration)*.26)
                    for bounce in range(3):
                        span=2*speed/9.81
                        if age<span:
                            e.y+=age*(speed-4.905*age)
                            break
                        age-=span;speed*=.41
                e.rotation=(270*k,183*dest.z*k,0)
            for e,start,dest,delay,rot in self.drops:
                u=clip((t-delay)/.84)
                e.position=lerp(start,dest,u)
                e.y+=(start.y-dest.y)*u*(1-u)
                e.rotation=rot*ease(u)
                e.set_shader_input('scorch',ease((t-delay-.84)/2.85))
        if self.hall is None and z<1.62 and x>2.5:
            self.hall=t;g['sound']('arc')
            g['announce']('Live wires! Keep to the centre.',3.)
        if self.hall is not None:
            self.breaker.update(t-self.hall)
            for i,(e,tip) in enumerate(self.wires):
                u=max(0.,t-self.hall-i*.44)
                e.rotation_x=89*(1-ease(u/.64))+22*sin(7*u)*exp(-.89*u)
                e.rotation_z=8*sin(3*u+i)
                tip.enabled=g['settings']['effects'] and u>.5 and (u%1.87<.124 or .63<u%1.87<.71)

