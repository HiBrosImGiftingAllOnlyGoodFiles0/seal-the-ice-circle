import os
from pathlib import Path
from panda3d.core import Filename
import ursina

def run(g):
    app=g['app'];ep=g['morning'];inp=g['input'];p=g['player']
    def wait(seconds):
        for _ in range(int(round(seconds*10))):
            ursina.time.dt=.1;g['update']()
    def snap(name):
        wait(.2)
        for i in range(3):app.graphicsEngine.renderFrame()
        if os.getenv('SEAL_SCREENSHOTS'):app.win.getScreenshot().write(Filename.fromOsSpecific(str(Path(os.environ['SEAL_SCREENSHOTS'])/(name+'.png'))))
    ep.begin(True);wait(2);inp('1');wait(2);inp('e');wait(5);inp('e')
    assert g['phase']=='read',g['phase']
    p.position=g['home_pos']((-.85,0,2.35));inp('f');wait(2.8)
    assert g['phase']=='archive'
    snap('oldtv')
    p.position=(3.7,.02,1.6);p.rotation_y=64;p.camera_pivot.rotation_x=19;snap('oldhome')
    p.position=(5,.01,2.65);inp('e');wait(1);inp('e')
    assert ep.memory.stage==2
    p.position=(5,.02,-6.3);inp('e');wait(2)
    assert g['phase']=='landing'
    m=ep.memory
    snap('hall')
    def walk(z):
        ursina.mouse.velocity=ursina.Vec2(0,0)
        ursina.held_keys['w']=1
        for _ in range(460):
            ursina.time.dt=1/60
            p.update();g['update']()
            if p.z>z:break
        ursina.held_keys['w']=0
        assert p.z>z,('blocked',p.position)
    for floor in (1,2,0,1,2):
        p.position=(-3.23,.01,.3);p.rotation_y=0;p.camera_pivot.rotation_x=-8
        if floor==2:snap('steps')
        if floor==1 and not m.pages:
            walk(8.63)
            print('STAIR WALK',p.position,flush=True)
        p.position=(-3.23,3.2,8.8);wait(.2);assert m.floor==floor
        if floor and floor not in m.pages:
            p.position=(2.55,.02,.3);p.camera_pivot.rotation_x=10;inp('e');wait(1.7);assert not m.note.enabled;snap('mail')
            inp('j');assert g['letter_panel'].enabled;snap('journal');inp('j')
    p.position=(0,.02,.1);p.camera_pivot.rotation_x=4;inp('e');wait(.4)
    inp('escape');age=g['elapsed'];wait(.8);assert g['elapsed']==age;inp('escape');wait(1.5)
    assert m.open==1 and not m.gate.enabled
    snap('elevator')
    walk(3.2);print('CABIN WALK',p.position)
    for k in '123':inp(k)
    assert m.keys==''
    for k in '019':inp(k)
    assert g['phase']=='ride'
    snap('closing_doors');wait(8.4);snap('zero');wait(4)
    assert ep.result=='lost'
    inp('escape');assert g['menu'].enabled
    print('MEMORY PASS: channel, key, 5 flights, mailbox, pause, wrong code, lift, floor zero, menu')

