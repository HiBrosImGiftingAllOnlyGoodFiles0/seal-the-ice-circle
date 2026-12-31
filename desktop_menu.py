"""Desktop title screen and keyboard navigation."""
from polar_title import PolarTitle
from ursina import Entity, Mesh, Button, Text, camera, scene, color, application, Vec3
from ursina.shaders import unlit_shader
import math
from pathlib import Path
from panda3d.core import FontPool

class DesktopMenu:
    def __init__(self,g):
        self.g=g
        self.polar=PolarTitle()
        root=g['menu']
        self.index=0
        self.time=0.
        self.aspect=None
        self.actions=(g['start_game'],g['open_options'],application.quit)
        # Smooth lateral fade. Keep the right side bright for the seal.
        verts=[];cs=[];tris=[]
        for j,(x,a) in enumerate([(0,249),(.295,228),(.43,111),(.62,5),(.92,2),(1,44)]):
            verts.extend([(x-.5,-.5,0),(x-.5,.5,0)])
            cs.extend([color.rgba32(4,13,20,a),color.rgba32(9,22,32,a)])
            if j:tris+= [(j*2-2,j*2-1,j*2),(j*2,j*2-1,j*2+1)]
        self.fade=Entity(parent=root,model=Mesh(vertices=verts,triangles=tris,colors=cs),
                         double_sided=True,z=.12,shader=unlit_shader)
        self.left=Entity(parent=root)
        self.right=Entity(parent=root)
        ink=color.rgb32(216,233,231)
        gold=color.rgb32(248,179,99)
        muted=color.rgb32(142,180,187)
        def line(parent,x,y,w,h,tint):
            return Entity(parent=parent,model='quad',x=x,y=y,scale=(w,h),color=tint,z=.035)
        def label(parent,x,y,value,scale,tint,align=-.5):
            return Text(parent=parent,text=value,origin=(align,0),x=x,y=y,scale=scale,color=tint,z=-.009)
        # A compass rose picked out in brass. Separate meshes keep its size
        # independent of the screen ratio and of the 3D focal length.
        badge=Entity(parent=self.left,position=(.025,.363,0))
        ring=[(.024*math.cos(i*math.pi/24),.024*math.sin(i*math.pi/24),0) for i in range(49)]
        Entity(parent=badge,model=Mesh(vertices=ring,mode='line',thickness=1),color=gold,shader=unlit_shader)
        spikes=[]
        for i in range(8):
            a=math.pi*i/4; dx,dy=math.sin(a),math.cos(a)
            length=.034 if i%2==0 else .017
            spikes.extend([(dx*length,dy*length,0),(-dy*.004,dx*.004,0),(dy*.004,-dx*.004,0)])
        Entity(parent=badge,model=Mesh(vertices=spikes),double_sided=True,color=gold,shader=unlit_shader)
        label(self.left,.077,.365,'S E A L    /    T H E   I C E   C I R C L E',.78,muted)
        self.title=label(self.left,-.005,.216,'',4.56,color.rgb32(236,246,244))
        if Path('C:/Windows/Fonts/georgia.ttf').is_file():
            serif=FontPool.loadFont('georgia.ttf')
            if serif:
                serif.setPixelsPerUnit(128)
                self.title._font=serif
        self.sub=label(self.left,.006,.116,'',.98,gold)
        self.choice=Entity(parent=self.left)
        line(self.choice,.237,0,.473,.069,color.rgba32(53,121,135,132))
        line(self.choice,.237,.034,.473,.0013,color.rgba32(135,219,220,113))
        line(self.choice,.237,-.034,.473,.0013,color.rgba32(135,219,220,70))
        self.chevron=label(self.choice,.424,0,'>',1.04,gold)
        self.buttons=[]
        for i,title in enumerate(('BEGIN','SETTINGS','EXIT')):
            y=-.006-i*.084
            button=Button(parent=self.left,text='',scale=(.473,.072),x=.237,y=y,
                          color=color.clear,highlight_color=color.rgba32(98,165,164,36),
                          pressed_color=color.rgba32(115,177,178,71),on_click=self.actions[i])
            button.on_mouse_enter=lambda i=i:self.select(i)
            number=label(self.left,.024,y,'0'+str(i+1),.75,muted)
            item=label(self.left,.093,y,title,1.13,ink)
            self.buttons.append((number,item))
        self.indicator=line(self.choice,.002,0,.005,.068,gold)
        line(self.left,.235,-.276,.47,.0014,color.rgba32(184,212,220,103))
        self.keys=label(self.left,0,-.332,'',.79,muted)
        self.resume=label(self.left,0,-.374,'',.83,gold)
        label(self.left,0,-.435,'BETA   0.9.0    /    02    /    EMBER    •    PC',.72,muted)
        line(self.right,-.066,-.414,.141,.046,color.rgba32(6,28,42,175))
        label(self.right,-.019,-.414,'02 : 17',.87,ink,.5)
        self.select(0)

    def select(self,i):
        self.index=i%3
        self.choice.y=-.006-self.index*.084
        for j,(num,item) in enumerate(self.buttons):
            num.color=color.rgb32(245,179,96) if j==self.index else color.rgb32(116,153,168)
            item.color=color.rgb32(255,225,182) if j==self.index else color.rgb32(167,193,201)
            item.x=.105 if j==self.index else .092

    def input(self,key):
        if key in ('up arrow','w'):self.select(self.index-1)
        if key in ('down arrow','s'):self.select(self.index+1)
        if key in ('enter','space'):self.actions[self.index]()

    def show(self):
        g=self.g
        camera.parent=scene
        camera.fov=49
        g['world'].hide()
        self.polar.root.enabled=True
        if g['lens_active']:
            camera.set_shader_input('desaturate',.02)
            camera.set_shader_input('blur_strength',0.)
        self.aspect=None
        self.update(0)

    def update(self,dt):
        g=self.g
        if self.aspect!=camera.aspect_ratio:
            self.aspect=camera.aspect_ratio
            self.fade.scale_x=self.aspect
            self.left.x=-self.aspect*.419
            self.right.x=self.aspect*.425
            ru=g['settings']['language']=='ru'
            self.resume.text=('R     Вторая ночь' if ru else 'R     Second night') if g['morning'].unlocked else ''
            self.title.text='Тюлень' if ru else 'Seal'
            self.sub.text='Л Е Д Я Н О Й     К Р У Г' if ru else 'T H E   I C E   C I R C L E'
            self.keys.text='W / S     Выбор      ENTER     Открыть' if ru else 'W / S     Select      ENTER     Open'
        self.time+=dt if g['settings']['effects'] else 0
        t=self.time
        g['lighting'].update(dt)
        self.chevron.x=.421+.006*math.sin(3*t)
        self.polar.update(t,g)

