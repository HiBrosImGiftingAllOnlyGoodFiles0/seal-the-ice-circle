"""Dispatch room reached from the lift on floor zero."""
from ursina import camera, color, Vec2, Vec4, scene
from interior import Batch
from night_scenes import ease
from control_room import equipment
from ursina.shaders import unlit_shader

class Shift:
    def __init__(self,ep):
        self.ep=ep
        self.g=g=ep.g
        ep.blank()
        ep.mode('dispatch')
        from airborne import drift
        drift(g,(0,1.53,1.16),(6,2.8,4.8,.026),(.69,.9,.98),.42,306)
        ep.grade((1.,1.,1.))
        g['teleport']((0,.02,-2.9))
        w=g['world'];p=g['Prop'];batch=Batch(w);b=batch.box
        def wall(pos,size,c,kind='wall'):
            b(pos,size,c,kind)
            p(parent=w,position=pos,scale=size,collider='box')
        wall((0,-.1,0),(7,.2,8),(112,111,99),'tile')
        wall((0,3.1,0),(7,.2,8),(113,109,99))
        for x in (-3.45,3.45):wall((x,1.5,0),(.15,3,8),(122,118,104))
        for z in (-3.95,3.95):wall((0,1.5,z),(7,3,.15),(122,118,104))
        wall((0,.76,1.65),(3.3,.12,.88),(103,78,56),'oak')
        for x in (-1.42,1.42):
            wall((x,.37,1.65),(.12,.74,.69),(77,80,74),'steel')
        b((-.78,.91,1.64),(.58,.18,.39),(62,69,65),'steel')
        b((-.78,1.02,1.64),(.35,.025,.18),(162,180,112))
        b((-.56,1.21,1.75),(.018,.43,.018),(112,111,99),'steel')
        for i in range(7):
            b((-.78,.89+i*.018,1.43),(.34,.008,.016),(96,98,86))
        for x in (-3.2,3.2):
            batch.cable([(x,2.8,-3.8),(x,2.73,2.9),(x*.85,1.1,3.75)],.023)
        p(parent=w,model='cube',position=(0,2.95,0),scale=(1.5,.07,.26),
          color=color.rgb32(213,216,190),shader=unlit_shader)
        equipment(self,batch,wall)
        self.lamp=p(parent=w,model='sphere',position=(-.48,1.07,1.46),scale=.045,
                    color=color.rgb32(235,120,43),shader=unlit_shader)
        batch.build(g)
        self.state=0;self.changed=0
        scene.set_shader_input('mist_color',Vec4(.04,.045,.05,.22))
        scene.set_shader_input('mist_range',Vec2(4,15))
        g['sound']('shaft',True)

    def near(self,x,z,r=1.35):
        p=self.g['player']
        return (p.x-x)**2+(p.z-z)**2<r*r

    def input(self,key):
        if self.g['phase']!='dispatch':return
        if key=='f' and self.state==2 and self.near(.62,1.13):
            from darkroom import Darkroom
            self.ep.darkroom=Darkroom(self.ep)
            return
        if key!='e':return
        g=self.g
        if self.state==0 and self.near(-.78,1.13):
            self.state=1;self.changed=g['elapsed'];g['sound']('echo0')
        elif self.state==1 and self.near(.62,1.13):
            self.state=2;self.changed=g['elapsed'];g['sound']('rustle')
        elif self.state==2 and self.near(-.78,1.13):
            pos,rot=camera.world_position,camera.world_rotation
            self.ep.mode('shift_end')
            camera.position=pos
            camera.rotation=rot
            self.changed=0
            g['sound']('lift_run')
        self.scope.set_shader_input('tuning',float(self.state))

    def tick(self,t,dt):
        L=self.ep.tr;g=self.g
        self.lamp.color=color.rgb32(239,156,56) if int(t*2)%3 else color.rgb32(61,39,21)
        if g['phase']=='shift_end':
            camera.fov=90-18*ease(t/3.4)
            self.ep.lid(ease((t-3)/2))
            self.ep.text('','',L('Смена закончилась. На другом конце ответили.','Shift over. Someone answered.'),'')
            if t>5.6:self.ep.end('shift')
            return
        goal=[L('Проверь рацию','Inspect radio'),L('Прочти журнал','Read log'),L('Передай ответ по рации','Reply on radio')][self.state]
        x=.62 if self.state==1 else -.78
        hint=L('[E]  Взаимодействовать','[E]  Interact') if self.near(x,1.13) else L('Подойди к столу.','Approach the desk.')
        msg=''
        if t-self.changed<6 and self.state==1:msg=L('«Диспетчер, вы на нулевом этаже. Кто вы?»','“Dispatcher, you are on floor zero. Who are you?”')
        if t-self.changed<6 and self.state==2:msg=L('В журнале моя подпись. Дата завтрашняя.','My signature is in the log. The date is tomorrow.')
        if self.state==2:
            goal=L('Выбери, кому ответить','Choose whom to answer')
            if self.near(.62,1.13):
                hint=L('[F]  Проявить плёнку     •     [E]  Ответить у рации','[F]  Develop film     •     [E]  Reply at radio')
            else:
                hint=L('[E]  Ответить     •     [F]  Плёнка у журнала','[E]  Reply     •     [F]  Film at logbook') if self.near(-.78,1.13) else L('Рация слева, плёнка у журнала справа','Radio on left, film by log on right')
        self.ep.text(goal,hint,msg,L('VIII   /   НОЧНАЯ СМЕНА','VIII   /   NIGHT SHIFT'))
