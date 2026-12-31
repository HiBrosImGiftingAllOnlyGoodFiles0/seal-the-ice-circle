"""Branching epilogue, entered from the constellation. No timers outside game time."""
from ursina import Vec3,Vec4,Text,Button,Entity,camera,color,mouse,scene,lerp
from night_scenes import Bed,Shore,wreck,ease,boat,box
from paper_world import PaperFall,Stream
from math import atan, tan, radians, degrees

WINDOW=(7,0,7.5)
LEDGE=(4.14,0,7.05)
DRAWER=(-10.,0,5.6)
LETTER=(-.9,0,7.0)
TV=(-.9,0,1.22)
LOST={'rewind','archive','threshold','landing','ride'}
WALK={'darkroom','archive','landing','dispatch','again','read','glass','carry_boat','drawer','screen','shelf'}

class SecondMorning:
    def __init__(self,g):
        self.g=g
        self.active=False
        self.shore=None
        self.checkpoint=g['settings_path'].with_name('second_morning.sav')
        self.unlocked=not g['SMOKE'] and self.checkpoint.is_file()
        self.choice=Entity(parent=camera.ui,z=-.28,enabled=False)
        self.buttons=[]
        for index in range(2):
            b=Button(parent=self.choice,scale=(.535,.099),x=(index-.5)*.568,y=-.397,
                     color=color.rgb32(14,38,51),highlight_color=color.rgb32(47,80,84),
                     pressed_color=color.rgb32(18,40,44),on_click=lambda i=index:self.choose(bool(i)))
            label=Text(parent=self.choice,origin=(0,0),x=b.x,y=b.y,z=-.02,scale=.99)
            self.buttons.append(label)
        self.result=None

    def tr(self,ru,en):
        return ru if self.g['settings']['language']=='ru' else en

    @property
    def walking(self):
        return self.g['phase'] in WALK

    def lid(self,x):
        if self.g['lens_active']:camera.set_shader_input('lid',float(x))
        else:self.g['shade'].color=color.rgba32(0,0,0,int(255*x))

    def grade(self,rgb):
        if self.g['lens_active']:
            camera.set_shader_input('palette',Vec3(*rgb))
            for k in ('blur_strength','cold','desaturate'):camera.set_shader_input(k,0.)

    def mode(self,name):
        g=self.g
        g['setphase'](name)
        self.once=False
        g['player'].enabled=self.walking
        g['player'].cursor.enabled=self.walking
        mouse.locked=self.walking
        self.choice.enabled=False
        self.text('','','','')
        if not self.walking:
            camera.parent=scene
        else:
            camera.parent=g['player'].camera_pivot
            camera.position=(0,0,0);camera.rotation=(0,0,0);camera.fov=self.g['settings']['fov']
        self.lid(0)

    def text(self,goal='',hint='',message='',chapter=None):
        g=self.g
        chapter=chapter if chapter is not None else self.tr('V   /   ВТОРОЕ УТРО','V   /   SECOND MORNING')
        for k,s in [('chapter',chapter),('hud',goal),('hint',hint),('subtitle',message)]:
            g['assign_text'](g[k],s)
        g['hint'].color=color.rgb32(249,221,165)

    def begin(self,skip=False):
        g=self.g
        self.cleanup()
        self.active=self.unlocked=True
        g['hud'].y=.398
        if not g['SMOKE'] and not self.checkpoint.exists():
            try:
                with self.checkpoint.open('x',encoding='ascii') as f:f.write('02:17')
            except OSError:pass
        g['menu'].enabled=False
        g['desktop'].polar.root.enabled=False
        g['credits'].enabled=False
        g['shade'].color=color.clear
        g['clock'].text=''
        g['aftermath']=None
        for key in ('grain','vignette','frost','soft_haze'):g[key].enabled=False
        self.mode('blink')
        self.plugged=None
        if skip:self.bedtime()

    def blank(self):
        g=self.g
        g['clear']()
        g['night']=False
        scene.set_shader_input('fold',0.)
        scene.set_shader_input('ruins',0.)
        scene.set_shader_input('burn_age',0.)
        scene.set_shader_input('mist_color',Vec4(.04,.07,.07,0))
        scene.fog_density=0
        g['window'].color=color.rgb32(4,13,19)
        g['world'].set_shader_input('moment',0.)

    def bedtime(self):
        self.blank()
        self.mode('charge')
        self.grade((.51,.67,.92))
        self.bed=Bed(self.g)
        self.g['sound']('wind',True)
        self.lid(1.)
        self.buttons[0].text=self.tr('1    Отключить  /  10 %','1    Unplug  /  10 %')
        self.buttons[1].text=self.tr('2    На всю ночь  /  100 %','2    Overnight  /  100 %')

    def choose(self,plugged):
        if self.g['phase']!='charge' or not self.choice.enabled:return
        self.plugged=plugged
        self.mode('place')
        self.g['sound']('rustle' if plugged else 'latch')

    def wake(self, escaped=False):
        if self.plugged and not escaped:
            # Keep the choice, yield input and the camera to the real escape.
            g=self.g
            self.bed=None
            self.active=False
            self.lid(0.)
            self.grade((1.,.84,.74))
            g['ruined']=False
            g['begin_aftermath']()
            g['aftermath'].repeat=True
            g['player'].enabled=g['player'].cursor.enabled=mouse.locked=True
            camera.parent=g['player'].camera_pivot
            camera.position=camera.rotation=(0,0,0)
            camera.fov=g['settings']['fov']
            g['player'].camera_pivot.rotation_x=6
            g['announce'](self.tr('Снова 8:88. Выберись из квартиры ещё раз.','8:88 again. Escape the apartment once more.'),6)
            return
        self.active=True
        g=self.g
        self.bed=None
        g['ruined']=self.plugged
        g['apartment']()
        g['world'].set_shader_input('moment',0.)
        scene.set_shader_input('ruins',float(self.plugged))
        g['seal'].enabled=False
        g['teleport']((-8.35,.02,3.89))
        g['player'].rotation_y=-18
        g['player'].camera_pivot.rotation_x=23
        g['player'].speed=.95 if self.plugged else 1.75
        g['bedroom_door'].rotation_y=-95
        g['door_leaf'].collider=None
        g['bedroom_door_open']=True
        if self.plugged:
            self.mode('drawer')
            self.grade((1.01,.915,.84))
            self.statue=wreck(g)
            g['sound']('ear_ring')
        else:
            self.mode('again')
            self.grade((.93,1.,1.07))
            g['bedside_clock'].text='2:17'
            g['alarm']=g['sound']('alarm',True)
            box(g,g['world'],(-7.68,.678,5.86),(.179,.022,.295),(14,20,23),'steel')
            box(g,g['world'],(-7.68,.69,5.86),(.162,.003,.258),(32,108,141))
        self.lid(1.)

    def near(self,pos,dist=2.45):
        return self.g['near'](pos,dist)

    def walk_text(self,phase,t):
        g=self.g;L=self.tr
        if not g['inside_home'](g['player'].x,g['player'].z) or g['player'].y<-.5:
            g['player'].position=g['last_safe']
        elif g['player'].y<.55:g['remember_safe']()
        if g['player'].y>.55:g['player'].y=.04
        g['update_particles'](.01)
        if phase in ('drawer','again'):self.lid(1.-ease(t/2.1))
        if phase=='again':
            self.text('02:17    /    10 %',L('[E]   Выключить будильник','[E]   Stop the alarm'),
                      L('Нет ни дыма, ни огня. Это утро уже было.','No smoke. No fire. I know this morning.') if t<6 else '')
        elif phase=='read':
            self.text(L('Знакомый почерк','Familiar handwriting'),L('[E] Взять письмо','[E] Take the letter') if self.near(LETTER) else L('[F] Настроить старый канал','[F] Tune the old channel') if self.near(TV)
                      else L('Письмо у чашек. Или проверь телевизор.','Find the letter by the cups or check the TV.'))
        elif phase=='glass':
            self.text(L('Окно на кухне','Kitchen window'),
                L('[E]   Посмотреть в окно       [F]   Сложить лодочку','[E]   Look outside       [F]   Fold a boat') if self.near(WINDOW)
                else L('Подойди к окну у кухни.','Go to the window by the kitchen.'),
                L('На обороте: «Если за окном бумага, сложи из письма лодку».','On the back: “If the sky is paper, fold this letter into a boat.”') if t<10 else '')
        elif phase=='carry_boat':
            self.text(L('Бумажная лодка','Paper boat'),L('[E]   Открыть дверь','[E]   Open the door') if self.near(g['DOOR_POS'])
                      else L('Неси лодочку к входной двери.','Take the boat to the front door.'))
        else:
            pos,idx,goal,act,story={
             'drawer':(DRAWER,0,L('Осмотри тумбу у кровати.','Search the bedside cabinet.'),
                       L('Выдвинуть ящик','Pull out the drawer'),L('Всё выгорело. Что уцелело?','What survived the fire?')),
             'screen':(TV,1,L('Проверь тумбу под телевизором.','Check the TV stand.'),
                       L('Смахнуть пепел','Brush the ash away'),L('Обугленный снимок. На нём телевизор.','A scorched photo of the television.')),
             'shelf':(LEDGE,2,L('Верхняя полка над книгами, у окна.','Top shelf above the books, near the window.'),
                      L('Взять чёрную фигурку','Take the black figurine'),L('В стекле отразилась красная искра. Выше.','A red spark in the glass. Higher up.'))
            }[phase]
            self.text(L('Поиск','Search')+f'   {idx} / 3',('[E]   '+act) if self.near(pos) else goal,story if t<6 else '',
                      L('V   /   ПОСЛЕ ОГНЯ','V   /   AFTER THE FIRE'))

    def input(self,key):
        g=self.g;p=g['phase']
        if p in ('darkroom','call_home'):return self.darkroom.input(key)
        if p in ('dispatch','shift_end'):return self.shift.input(key)
        if p in LOST:return self.memory.input(key)
        if p=='read' and key=='f' and self.near(TV):
            from lost import Memory
            self.memory=Memory(self);return
        if p=='charge' and key in ('1','2'):self.choose(key=='2')
        if p=='rest' and key=='e':
            self.mode('sleep');g['sound']('rustle')
        if p=='again' and key=='e':
            g['stop_sound'](g['alarm']);g['alarm']=None;self.mode('read')
        if p=='read' and key in ('t','e') and self.near(LETTER):
            g['letter'].enabled=False;self.mode('glass');g['sound']('rustle')
        if p=='glass' and self.near(WINDOW):
            if key=='e':
                self.mode('peel')
                self.paper=PaperFall(g)
                g['sound']('rustle')
            if key=='f':
                self.mode('carry_boat');g['sound']('rustle')
                self.boat=boat(g,camera);self.boat.position=(.29,-.2,.56)
                self.boat.rotation_y=-25;self.boat.scale=.24
        if p=='carry_boat' and key=='e' and self.near(g['DOOR_POS']):
            g['dispose_tree'](self.boat);self.boat=None
            self.mode('coast');self.blank()
            self.grade((1.045,1.,.98))
            self.shore=Shore(g);self.lid(1.)
            g['sound']('floe',True);g['sound']('wind',True)
        if p=='crossing':self.crossing.input(key)
        if p=='coast' and key=='f' and g['elapsed']>1.5:
            from echo_bay import Crossing
            self.mode('crossing');self.crossing=Crossing(self)
        if p=='coast' and key=='e' and g['elapsed']>1.5:
            self.mode('release');g['sound']('water')
        if p=='drawer' and key=='e' and self.near(DRAWER):
            g['horror']['drawer'].z-=.25;self.mode('screen');g['sound']('latch')
        if p=='screen' and key=='e' and self.near(TV):
            g['horror']['tv'].enabled=True;g['horror']['tv'].color=color.rgb32(186,28,18)
            self.mode('shelf');g['sound']('rustle')
        if p=='shelf' and key=='e' and self.near(LEDGE):
            self.mode('ruby');g['sound']('ice_crack')
            camera.position=(2.45,2.16,2.97);camera.rotation=(4,0,0);camera.fov=55

    def update(self,dt):
        self.animate(dt)
        # Match vertical framing on the player's ultrawide, also on resize.
        p=self.g['phase']
        base={'charge':61,'rest':61,'place':61,'sleep':61,'crossing':63,'coast':63,'release':63,'drift':65}.get(p)
        if p in ('peel','ruby'):base=camera.fov
        if base:
            camera.fov=degrees(2*atan(tan(radians(base/2))*camera.aspect_ratio/(16/9)))

    def animate(self,dt):
        g=self.g;t=g['elapsed'];p=g['phase'];L=self.tr
        g['world'].set_shader_input('moment',float(t))
        if p in ('darkroom','call_home'):return self.darkroom.tick(t,dt)
        if p in ('dispatch','shift_end'):return self.shift.tick(t,dt)
        if p in LOST:return self.memory.tick(t,dt)
        if self.walking:
            self.walk_text(p,t)
            return
        if p=='blink':
            self.lid(ease(t/1.7))
            if t>2.45:self.bedtime()
        elif p=='charge':
            self.lid(1-ease(t/1.5))
            if t>1.2:
                self.choice.enabled=True
                self.text('02:17    /    10 %','',L('Телефон на зарядке. До утра ещё далеко.','The phone is charging. Hours until dawn.'),L('V   /   ВТОРАЯ НОЧЬ','V   /   SECOND NIGHT'))
        elif p=='place':
            self.bed.move(t,self.plugged)
            if t>1.75:self.mode('rest')
        elif p=='rest':
            self.text(L('Под подушкой','Under the pillow') if self.plugged else L('На тумбочке','On the nightstand'),
                      L('[E]   Лечь спать','[E]   Go to sleep'),
                      L('Провод натянулся. Подушка нагревается.','The cable is taut. The pillow feels warm.') if self.plugged else L('Кабель отключён. Осталось 10 %.','Unplugged. 10% remaining.'),L('V   /   ВТОРАЯ НОЧЬ','V   /   SECOND NIGHT'))
        elif p=='sleep':
            camera.rotation_z=-7-58*ease(t/2.6)
            camera.y=1.06-.58*ease(t/2.7)
            self.lid(ease(t/2.25))
            if t>2.3:
                g['clock'].text='06:41    /    '+('100 %' if self.plugged else '10 %')
                if self.plugged and not self.once:
                    self.once=True;g['sound']('fire_crackle')
            if t>4.15:g['clock'].text='';self.wake()
        elif p=='ruby':
            u=ease(t/4.5)
            camera.z=2.97+.22*u;camera.fov=55.-10*u
            self.statue.stage.y=1.87+.085*u
            self.statue.stage.rotation_y=-20*u
            self.text('','',L('Лёд растаял. Сердце осталось горячим.','The ice melted. The heart stayed warm.') if t>2.8 else '','')
            self.lid(ease((t-7.)/1.4))
            if t>8.55:self.end('untilted')
        elif p=='peel':
            self.paper.update(t)
            if t>2.1 and not self.once:g['sound']('ice_crack');self.once=True
            self.text('','',L('Это… листок.','It’s… a sheet of paper.') if 1.6<t<4.9 else '','')
            self.lid(ease((t-7.1)/1.2))
            if t>8.4:
                self.paper=None
                self.mode('drift');self.blank()
                self.stream=Stream(g);self.lid(1.);g['sound']('ear_ring');g['sound']('floe',True)
        elif p=='drift':
            self.stream.update(t)
            self.lid(max(1-ease(t/1.2),ease((t-10.2)/1.5)))
            if t>12.5:self.end('sand')
        elif p=='crossing':self.crossing.tick(t,dt)
        elif p in ('coast','release'):
            free=p=='release'
            self.shore.tick(t+2. if free else t,t if free else 0.)
            self.lid(ease((t-8.5)/2.) if free else 1-ease(t/1.55))
            self.text('',L('[E] Отпустить тюленя     [F] Ответить на сигнал','[E] Let go     [F] Answer the signal') if not free and t>1.5 else '',
                L('Лодочка вернётся одна. И это хорошо.','The boat will come back alone. That’s all right.') if free and 2.8<t<8.4 else '','')
            if free and t>10.7:self.end('dawn')

    def end(self,result):
        g=self.g
        self.cleanup()
        self.result=result
        g['finish_game']()
        g['credits'].scale=1.46
        title={'print':self.tr('ДО ЗВОНКА','BEFORE THE ALARM'),'shift':self.tr('НОЧНАЯ СМЕНА','NIGHT SHIFT'),'lost':self.tr('НУЛЕВОЙ ЭТАЖ','FLOOR ZERO'),'echo':self.tr('ДВА ГОЛОСА','TWO VOICES'),'dawn':self.tr('РАЗОМКНУТЫЙ КРУГ','THE CIRCLE OPENS'),
               'untilted':'UNTILTED','sand':self.tr('ПЕСЧИНКИ','GRAINS OF SAND')}[result]
        note={'print':self.tr('В 02:16 я разбудил себя. На пятом снимке уже утро.','At 02:16 I woke myself up. In the fifth print, it is morning.'),'shift':self.tr('На другом конце ответили моим голосом.','The voice on the line was mine.'),'lost':self.tr('Лифт уехал. На коврике остались мокрые следы.','The lift left. Wet tracks remained on the mat.'),'echo':self.tr('В 06:42 я услышал их обоих.','At 06:42 I heard them both.'),'dawn':self.tr('Хорошая концовка   /   Впервые наступило утро.','Good ending   /   Morning came at last.'),
              'untilted':self.tr('Внутри рубина всё ещё идёт снег.','It still snows inside the ruby.'),
              'sand':self.tr('Плохая концовка   /   В комнате больше некому проснуться.','Bad ending   /   Nobody is left to wake up.')}[result]
        g['credits'].text=title+'\n\n'+note+'\n\n'+self.tr('R   Вторая ночь        ESC   В меню','R   Second night        ESC   Main menu')

    def cleanup(self):
        g=self.g
        self.memory=self.shift=self.darkroom=None
        self.crossing=None
        if self.shore:self.shore.close();self.shore=None
        if getattr(self,'boat',None):g['dispose_tree'](self.boat);self.boat=None
        self.active=False
        self.result=None
        self.choice.enabled=False
        self.lid(0.)
        self.grade((1.,1.,1.))
        g['ruined']=False
        g['player'].speed=1.75
        self.statue=self.bed=self.paper=self.stream=None
        scene.set_shader_input('fold',0.)
        scene.set_shader_input('ruins',0.)

