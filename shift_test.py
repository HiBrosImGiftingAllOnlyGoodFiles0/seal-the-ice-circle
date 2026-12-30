def run(g):
    from lost import Memory
    from night_shift import Shift
    import ursina
    ep=g['morning']
    ep.begin(True)
    ep.memory=Memory(ep)
    ep.mode('ride')
    g['elapsed']=7
    g['input']('f')
    assert g['phase']=='dispatch'
    p=g['player']
    import os
    from pathlib import Path
    from panda3d.core import Filename
    def capture(name):
        folder=os.environ.get('SEAL_SCREENSHOTS')
        if not folder:return
        app=g['app']
        for _ in range(4):
            ursina.time.dt=.016
            g['update']()
            app.graphicsEngine.renderFrame()
        app.win.getScreenshot().write(Filename.fromOsSpecific(str(Path(folder)/(name+'.png'))))
    capture('dispatch')
    p.position=(0,.02,.16)
    p.camera_pivot.rotation_x=18
    capture('receiver')
    for x,state in [(-.78,1),(.62,2),(-.78,3)]:
        p.position=(x,.02,1.1)
        g['input']('e')
        if state<3:assert ep.shift.state==state
    assert g['phase']=='shift_end'
    assert ursina.camera.world_y>1
    capture('reply')
    for _ in range(65):
        ursina.time.dt=.1
        g['update']()
    assert ep.result=='shift'
    print('NIGHT SHIFT PASS')
