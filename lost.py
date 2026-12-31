"""A self-contained branch of the second morning. All timing follows the game clock."""
from ursina import Vec2,Vec3,Vec4,camera,scene,color
from math import sin,cos,exp,hypot
from night_scenes import ease
from uncanny import restore
import landing

class Memory:
    def __init__(self,ep):
        self.ep=ep;self.g=g=ep.g;self.L=ep.tr
        self.mode('rewind')
        camera.position=g['home_pos']((-.9,1.55,2.77));camera.rotation=(7,180,0);camera.fov=69
        g['sound']('tape')
        self.stage=0;self.pages=set();self.keys='';self.post_time=None
        self.open=0.;self.call=None;self.note_until=0;self.msg='';self.floor=0

    def mode(self,name):
        self.ep.mode(name)
        self.note_until=0

    def near(self,x,z,d=1.65):
        p=self.g['player']
        return hypot(p.x-x,p.z-z)<d

    def show(self,goal,hint,extra=''):
        L=self.L
        self.ep.text(goal,hint,self.msg if self.g['elapsed']<self.note_until else extra,
                     L('VII   /   ПОТЕРЯННЫЕ ВОСПОМИНАНИЯ','VII   /   LOST MEMORIES'))

    def say(self,ru,en,seconds=4):
        self.note_until=self.g['elapsed']+seconds;self.msg=self.L(ru,en)

    def old_home(self):
        g=self.g;self.ep.blank();self.mode('archive')
        self.ep.grade((1.,1.,1.))
        self.h,self.seal=restore(g)
        g['teleport']((-.87,.03,5.6));g['player'].camera_pivot.rotation_x=4
        g['sound']('wind',True)
        self.say('Квартира стала больше. На экране — дата, которой нет.','The room grew. The date on the screen never existed.',5)
        self.tag=landing.sign(g['world'],'0.1.9',-.98,1.98,6.944,4,(223,230,203))
        self.key=g['Prop'](parent=g['world'],enabled=False)
        for x,w,h in ((0,.29,.038),(-.16,.1,.105),(.12,.04,.109)):
            g['Prop'](parent=self.key,model='cube',x=x,scale=(w,h,.034),unlit=True,color=color.rgb32(246,179,69))

    def lobby(self):
        g=self.g;self.ep.blank();self.mode('landing')
        self.ep.grade((.99,1.,.985))
        g['teleport']((0,.04,-3.24))
        scene.set_shader_input('mist_color',Vec4(.045,.055,.061,.46))
        scene.set_shader_input('mist_range',Vec2(4.,18.))
        landing.build(self)
        from airborne import drift
        drift(g,(0,2.5,1.5),(8,5,9,.04),(.83,.85,.68),-.34,440)
        g['sound']('shaft',True)
        self.say('На ключе выбито 217. Ящик на каждом этаже один и тот же.','217 is stamped on the key. Every floor has the same mailbox.',6)

    def input(self,key):
        g=self.g;t=g['elapsed'];p=g['phase'];L=self.L
        if p=='ride' and key=='f' and t>6:
            from night_shift import Shift
            self.ep.shift=Shift(self.ep);return
        if p=='archive' and key=='e':
            if not self.stage and self.near(6.2,2.3,2):
                self.stage=1;self.hit=t;g['sound']('rustle')
                self.say('Под тюленем что-то звякнуло.','Something rattled underneath the seal.')
            elif self.stage==1 and self.near(5.65,2.13,2) and t-self.hit>.8:
                self.stage=2;self.key.enabled=False;g['sound']('latch')
                self.say('217. Это номер нашего почтового ящика.','217. Our mailbox number.')
            elif self.stage==2 and self.near(5,-7.6,1.94):
                self.mode('threshold');camera.position=(5,1.62,-5.8);camera.rotation=(4,180,0);g['sound']('lift_door')
        elif p=='landing':
            if key=='e' and self.near(2.57,1.51,1.62):
                if self.floor==0:
                    self.say('«Письма остались на втором и седьмом».','“Letters were left on floors two and seven.”')
                    g['sound']('echo4')
                elif self.post_time is None:
                    self.pages.add(self.floor);self.post_time=t;g['sound']('latch')
                    if self.floor==1:self.say('Листок 1   /   «Код начинается с нуля. Дальше единица».','Page 1   /   “Start with zero. Then one.”',6)
                    else:self.say('Листок 2   /   «Последняя цифра — девять. Не смотри назад».','Page 2   /   “Nine comes last. Do not look back.”',6)
                    if len(self.pages)==2:self.outer.text='--';g['sound']('echo0')
                return
            if len(self.pages)<2:return
            if key=='e' and self.near(0,1.66,1.58) and self.call is None:
                self.call=t;g['sound']('lift_door');return
            if g['player'].z>2.54 and self.open>=1:
                if key=='backspace':self.keys=self.keys[:-1]
                if key in '0123456789' and len(key)==1:
                    self.keys+=key;g['sound']('latch')
                    if len(self.keys)==3:
                        if self.keys=='019':
                            self.post_time=None
                            self.mode('ride');g['sound']('lift_door');g['sound']('lift_run')
                            camera.position=(0,1.71,3.58);camera.rotation=(3,180,0);camera.fov=78
                        else:
                            self.keys='';self.say('На экране было 0.1.9. Попробуй 019.','The TV read 0.1.9. Try 019.')
                            g['sound']('echo4')
                self.inner.text=self.keys+'_'*(3-len(self.keys))

    def tick(self,t,dt):
        g=self.g;ep=self.ep;p=g['phase'];L=self.L;pl=g['player']
        if p=='rewind':
            camera.fov=69-36*ease(t/1.7);camera.rotation_z=1.8*sin(29*t)*sin(t*2)
            ep.lid(ease((t-.93)/.72))
            if t>1.72:self.old_home()
        elif p=='archive':
            ep.lid(1-ease(t/.75))
            if pl.y<-.4:g['teleport']((0,.03,4))
            self.h['hand'].rotation_z=t*24
            self.h['shadow'].enabled=pl.x<3
            self.h['tv'].color=color.rgb32(*([35+int(16*sin(t*41))]*3))
            if self.stage:
                a=t-self.hit
                self.seal.x=6.2+.52*ease(a/.75)
                self.seal.y=.21*sin(min(1,a/.75)*3.14159)
                self.seal.rotation_y=-78*ease(a/.75)
                if self.stage==1:
                    self.key.enabled=True
                    self.key.position=(6.2-.55*ease(a/.69),max(.06,.17+1.63*a-4.905*a*a),2.3-.17*ease(a/.69))
                    self.key.rotation_z=360*ease(a/.67)
                    if a-dt<.43<=a:g['sound']('drop_key')
            if not self.stage:hint=L('[E]   Поднять тюленя','[E]   Lift the seal') if self.near(6.2,2.3,2) else L('Найди тюленя на полу у холодильника.','Find the seal near the fridge.')
            elif self.stage==1:hint=L('[E]   Взять ключ','[E]   Take key') if self.near(5.65,2.13,2) else L('Ключ на полу у тюленя.','Key on the floor by the seal.')
            else:hint=L('[E]   Выйти в подъезд','[E]   Enter stairwell') if self.near(5,-7.6,1.94) else L('К входной двери через коридор.','Take the hallway to the front door.')
            self.show('UNCANNY HOME   /   0.1.9',hint)
        elif p=='threshold':
            ep.lid(ease(t/.6))
            if t>.76:self.lobby()
        elif p=='landing':
            ep.lid(1-ease(t/.66))
            if pl.y<-.4:g['teleport']((0,.03,-3))
            if pl.z>8.68:
                pl.position=(-3.24,.035,-3.32);pl.air_time=0
                self.floor=(self.floor+1)%3;self.note_until=0
                self.next_floor.text=('02','07','01')[self.floor]
                self.number.text=('01','02','07')[self.floor]
                self.post_time=None;self.flap.rotation_x=0;self.note.enabled=False
                g['sound']('echo'+str(self.floor))
                if not self.floor:self.say('Я снова на первом. Лестница замкнулась.','Back on one. The stairs loop.')
            if self.call is not None:
                self.open=ease((t-self.call-.3)/1.15)
                if self.open==1 and self.gate.enabled:
                    self.gate.enabled=False;self.inner.text='___'
            landing.animate(self,t,dt)
            goal=L('Этаж ','Floor ')+('01','02','07')[self.floor]+L('    /    Письма ','    /    Letters ')+str(len(self.pages))+' / 2'+('   [J]' if self.pages else '')
            if pl.z>2.54 and abs(pl.x)<1.24:
                hint=L('Код из писем    /    Введи три цифры','Type the three digits from the letters')
            elif self.call is not None:hint=L('Зайди в лифт.','Step inside the lift.')
            elif len(self.pages)==2:hint=L('[E]   Вызвать лифт','[E]   Call lift') if self.near(0,1.66,1.58) else L('Подойди к лифту.','Go to the lift.')
            elif self.floor in self.pages or not self.floor:
                hint=L('Лестница слева от лифта. Ищи письма на 02 и 07.','Stairs left of lift. Find letters on 02 and 07.')
            else:hint=L('[E]   Открыть ящик 217','[E]   Open box 217') if self.near(2.57,1.51,1.62) else L('Оранжевый ящик справа от лифта.','Orange mailbox right of lift.')
            self.show(goal,hint)
        elif p=='ride':
            self.open=1-ease(t/1.48)+ease((t-5.6)/1.32)
            landing.animate(self,t,dt)
            camera.y=1.71+.029*sin(t*17)*ease(t/2)*exp(-max(t-5,0))
            if t>5.45:
                if not getattr(self,'returned',False):self.number.text='00'
                if not getattr(self,'returned',False):
                    self.returned=True;g['sound']('lift_door')
                    from night_scenes import pup
                    self.friend=pup(g,g['world']);self.friend.stage.position=(0,.07,.45)
                    self.friend.pup.rotation_y=151
                self.friend.head.rotation_z=7*sin(t*2.)
                camera.rotation_x=3+24*ease((t-5.5)/2)
                camera.z=3.58-.60*ease((t-6.5)/4)
            digits=('07','02','01','00','8:88','0.1.9')[min(5,int(t))]
            self.show(digits,L('[F] Остаться на смену','[F] Stay on shift') if t>6 else '',
                      L('Я забыл его здесь. А он помнил дорогу.','I left him here. He remembered the way.') if t>7 else '')
            ep.lid(ease((t-10.3)/1.6))
            if t>12:ep.end('lost')

