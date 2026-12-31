"""Project the currently usable object onto the actual game lens, including ultrawide."""
from ursina import Entity,Text,camera,color,Vec3
from panda3d.core import Point2
from story_stations import STATIONS

class Floe:
    def __init__(self,g):
        self.g=g
        self.root=Entity(parent=camera.ui,enabled=False,z=-.167)
        self.key=Entity(parent=self.root,model='quad',scale=.051,z=-.006)
        g['apply_tex'](self.key,'assets/floe.png')
        self.glyph=Text(parent=self.root,origin=(0,0),text='E',scale=1.14,z=-.012)
        self.tab=Entity(parent=self.root,model='quad',scale=(.221,.039),x=.11,color=color.rgba32(5,23,35,226))
        self.verb=Text(parent=self.root,origin=(-.5,0),scale=.83,x=.036,z=-.006,color=color.rgb32(225,250,255))
        self.label=None
        self.point=Point2()

    def target(self,p):
        g=self.g
        m=g['morning']
        if p=='dispatch':return (-.78 if m.shift.state!=1 else .62,1.25,1.13)
        if p=='darkroom':return ((-1.97,-1.97,1.7,1.7,0)[min(m.darkroom.stage,4)],1.28,1.63)
        if p=='landing':return (0,1.5,1.66) if len(m.memory.pages)==2 else (2.57,1.5,1.51)
        if p=='archive':return [(6.2,.43,2.3),(5.65,.23,2.13),(5,1.5,-7.6)][min(2,m.memory.stage)]
        if p in ('wake','again'):return (-10,.91,5.86)
        if p in ('read','letter','return_letter'):return (-.9,1.06,7.03)
        if p=='screen':return (-.9,1.22,1.14)
        if p=='drawer':return (-10,.58,5.63)
        if p=='shelf':return (4.14,2,7.05)
        if p=='find':return (6.2,.52,2.3)
        if p=='glass':return (7,1.65,7.62)
        if p=='carry_boat':return (5,1.5,-7.6)
        if p=='fill':return (8.25,1.7,-2.33)
        if p=='ice_drop':return (0,.29,-5)
        if p.startswith('quest_'):x,y,z=STATIONS[p[6:]][1]
        elif p in g['ACTIONS']:x,y,z=g['ACTIONS'][p][1]
        else:return None
        return (x,1.55 if p in ('window','mirror','quest_mirror','door','quest_chain','fire_exit') else .86,z)

    def tick(self,paused):
        g=self.g
        p=g['phase']
        hint=g['source_text'](g['hint']) or ''
        if paused or not g['settings']['hints'] or not g['player'].enabled or (g['storm'] and g['storm'].t is not None):
            self.root.enabled=False
            return
        door=not g['bedroom_door_open'] and g['night'] and p not in ('wake','inspect') and g['near'](g['BEDROOM_DOOR_POS'],1.6)
        if door:pos=(-5,1.32,4)
        elif p=='fire_exit' and g['near'](g['DOOR_POS'],1.7):pos=(5,1.42,-7.64)
        elif '[E]' in hint or '[Q / E]' in hint or hint.startswith('[F]'):
            pos=(-.9,1.25,1.16) if p=='read' and hint.startswith('[F]') else self.target(p)
        else:
            self.root.enabled=False
            return
        if pos is None:
            self.root.enabled=False
            return
        app=g['app']
        rel=app.cam.getRelativePoint(app.render,g['home_pos'](pos))
        visible=app.camLens.project(rel,self.point)
        self.root.enabled=True
        a=camera.aspect_ratio/2
        x,y=self.point
        x,y=(x*a,y*.5+.046) if visible and abs(y)<.94 else (-.103,-.304)
        self.root.x=max(-a+.046,min(a-.252,x))
        self.root.y=max(-.31,min(.333,y))
        label=('F' if hint.startswith('[F]') else 'E',g['settings']['language'])
        if label!=self.label:
            self.label=label
            self.glyph.text=label[0]
            self.verb.text='Взаимодействовать' if label[1]=='ru' else 'Interact'
            self.tab.scale_x=self.verb.width+.054
            self.tab.x=self.tab.scale_x*.5
