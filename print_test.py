"""Exercise the optional path, including wrong focus, pause, ending and menu."""
import os
from pathlib import Path
from panda3d.core import Filename
import ursina


def run(g):
    from night_shift import Shift
    ep=g['morning']
    ep.begin(True)
    ep.bed=None
    ep.shift=Shift(ep)
    key=g['input']
    p=g['player']
    app=g['app']
    def tick(n):
        for _ in range(n):
            ursina.time.dt=.1
            g['update']()

    def capture(name):
        tick(1)
        for _ in range(4):app.graphicsEngine.renderFrame()
        folder=os.environ.get('SEAL_SCREENSHOTS')
        if folder:
            app.win.getScreenshot().write(Filename.fromOsSpecific(str(Path(folder)/(name+'.png'))))

    p.position=(.62,.02,.81)
    key('f')
    assert g['phase']=='dispatch'
    p.x=-.78
    key('e')
    p.x=.62
    key('e')
    capture('choice')
    key('f')
    lab=ep.darkroom
    assert g['phase']=='darkroom' and ep.walking
    tick(10)
    capture('darkroom')
    key('e')
    assert lab.stage==0
    p.position=(-1.89,.02,.72)
    p.rotation_y=37
    key('e')
    key('q')
    assert lab.focus==0
    capture('defocus')
    for _ in range(3):key('e')
    assert lab.stage==2
    key('e')
    assert lab.stage==2
    p.position=(1.71,.02,.8)
    p.rotation_y=-39
    key('e')
    assert lab.stage==3
    tick(15)
    capture('developing')
    key('escape')
    t=g['elapsed']
    tick(21)
    assert lab.stage==3 and g['elapsed']==t
    key('escape')
    tick(22)
    assert lab.stage==4
    p.position=(0,.02,.48)
    p.rotation_y=0
    capture('flooded')
    key('e')
    assert g['phase']=='call_home' and not ep.walking
    tick(60)
    capture('call')
    tick(22)
    assert ep.result=='print' and g['phase']=='end'
    capture('seventh')
    key('escape')
    assert g['menu'].enabled and not ep.active
    print('PRINT PASS: journal, film, focus, developer, pause, call, seventh ending, menu')
