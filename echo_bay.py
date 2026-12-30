"""The far shore. A damped rudder, three independent floating radio relays."""
from math import sin,cos,exp
from ursina import camera,color,Vec3
from night_scenes import box,pup,ease

class Crossing:
    marks=((-1.48,2.5),(1.46,5.3),(0.,8.1))
    def __init__(self,ep):
        self.ep=ep
        g=ep.g
        self.x=.48;self.z=-.39;self.v=0.;self.lane=0;self.i=0
        self.last=-10.;self.miss=-10.;self.posts=[]
        self.kin=pup(g,g['world'])
        self.kin.stage.position=(.48,-2,9.7);self.kin.stage.scale=1.16
        for x,z in self.marks:
            base=g['Prop'](parent=g['world'],position=(x,0,z))
            box(g,base,(0,.06,0),(.42,.15,.42),(41,55,62),'steel')
            box(g,base,(0,.155,0),(.39,.05,.39),(244,105,34))
            box(g,base,(0,.48,0),(.055,.69,.055),(33,47,48))
            lamp=box(g,base,(0,.84,0),(.2,.26,.2),(255,181,75))
            box(g,base,(0,1.,0),(.26,.05,.26),(38,45,51))
            self.posts.append((base,lamp))
        self.shore=ep.shore
        self.shore.sea.set_shader_input('wake',Vec3(self.x,self.z,1))
        g['sound']('echo0')

    def input(self,key):
        if self.i==3:return
        g=self.ep.g;t=g['elapsed']
        if key in ('a','left arrow'):self.lane=max(-1,self.lane-1)
        if key in ('d','right arrow'):self.lane=min(1,self.lane+1)
        if key!='e':return
        x,z=self.marks[self.i]
        if abs(self.x-x)<.48 and abs(self.z-z)<1.15:
            self.i+=1;self.last=t
            g['sound']('echo'+str(self.i))
        elif t-self.miss>.65:
            self.miss=t;g['sound']('rustle')

    def tick(self,t,dt):
        ep=self.ep;L=ep.tr;g=ep.g
        done=self.i==3
        x,z=self.marks[min(self.i,2)]
        left=dt
        while left>0:
            h=min(left,.016);left-=h
            self.v+=(9.*((0 if done else self.lane*1.48)-self.x)-4.3*self.v+.64*sin(2.3*t))*h
            self.x+=h*self.v
            self.z+=h*min(1.04,max(0.,(z+(.49 if done else -.73)-self.z)*1.9))
        for j,(base,lamp) in enumerate(self.posts):
            base.y=.045*sin(t*2+j)
            base.rotation_z=6*sin(t*1.9+j)+19*exp(-3*max(0,t-self.last))*sin((t-self.last)*8)*(j==self.i-1)
            lamp.color=color.rgb32(91,244,235) if j<self.i else color.rgb32(255,178+int(67*sin(t*4)),55) if j==self.i else color.rgb32(52,68,71)
        u=ease((t-self.last)/5.) if done else 0.
        s=self.shore
        s.floe.x=-.48-2.3*ease(t/2.)
        self.posts[2][0].x=2.25*ease((t-self.last)/2.2) if done else 0
        s.tick(t,0.,self)
        s.paper.position=(self.x,.034+.031*sin(3*t),self.z)
        s.paper.rotation=(5*sin(2*t),20*self.v,6*cos(t*3)-8*self.v)
        s.sea.set_shader_input('wake',Vec3(self.x,self.z,1.-u))
        self.kin.stage.y=-1.+.885*ease((t-self.last)/2.) if done else -2
        self.kin.head.rotation_z=7*sin(1.3*t)
        s.actor.stage.position=(-.48-.42*u,-.22+.035*sin(t*2),self.z+.38+1.36*u)
        s.actor.pup.rotation_y=160-125*u
        for j,f in enumerate(s.actor.flippers):f.rotation_x=24*sin(t*5+j)
        chapter=L('VI   /   ОБРАТНЫЙ СИГНАЛ','VI   /   RETURN SIGNAL')
        if done:
            ep.text('','',L('Я думал, он звал меня. Он звал маму.','I thought he was calling me. He was calling his mother.'),chapter)
            ep.lid(ease((t-self.last-6.)/2.))
            if t-self.last>8.2:ep.end('echo')
            return
        goal=L('Ответь на сигнал','Answer the signal')+f'   {self.i} / 3'
        hint=L('A / D   К жёлтому огню','A / D   Steer toward amber')
        if abs(self.x-x)<.48:
            hint=L('[E]   Передать сигнал','[E]   Transmit') if abs(z-self.z)<1.15 else L('Подплываем…','Approaching…')
        msg=L('Рано. Подплыви ближе.','Too far. Move closer.') if t-self.miss<1.3 else ''
        if not msg and t-self.last<3:
            msg=L('Кто-то отвечает из-подо льда.','Something answers beneath the ice.') if self.i==1 else L('Это не эхо. Голос другой.','Not an echo. A different voice.')
        ep.text(goal,hint,msg,chapter)

