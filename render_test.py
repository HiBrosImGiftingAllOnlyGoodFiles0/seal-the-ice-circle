"""Inspect real camera targets from an offscreen run."""
from panda3d.core import Filename, PNMImage
from pathlib import Path
import os
def capture(g):
    folder=Path(os.environ['SEAL_SCREENSHOTS'])
    app=g['app']
    def shot(name,pose=None):
        if pose:
            x,z,yaw,pitch=pose
            g['teleport']((x,.01,z))
            g['player'].rotation_y=yaw
            g['player'].camera_pivot.rotation_x=pitch
        for i in range(4):
            g['lighting'].update(.016)
            g['bathroom'].tick()
            app.graphicsEngine.renderFrame()
        app.win.getScreenshot().write(Filename.fromOsSpecific(str(folder/(name+'.png'))))
    shot('title')
    print('Renderer:',app.win.getGsg().getDriverRenderer())
    for kind in g['kinds']:
        for suffix in ('','_normal','_rough'):
            tex=g['material'](kind+suffix)
            assert tex.getXSize()==tex.getYSize()==g['settings']['textures']
    print('Material bindings PASS')
    g['start_game']()
    g['shade'].color=(0,0,0,0)
    from reflections import REFLECTIONS
    assert g['player'].isHidden(REFLECTIONS)
    for panel in g['plates']:panel.enabled=False
    for setting in ('off','high'):
        g['settings']['relief']=setting
        g['apply_relief']()
        shot('wall-'+setting,(-1.19,5.6,-60,7))
        shot('wood-'+setting,(4.17,3.54,-30,50))
    shot('living',(.68,4.18,-20,9))
    shot('prints',(-.25,5.69,-62,5))
    shot('rain',(7,6.32,0,-12))
    shot('bedroom',(-8.8,3.35,0,10))
    g['player'].cursor.enabled=False
    g['bedside_clock'].text='2:16'
    shot('negative',(-8.64,3.11,-5,22))
    g['bedside_clock'].text='2:17'
    g['player'].cursor.enabled=True
    shot('floor',(4.48,2.3,-26,22))
    g['setphase']('pet')
    g['water_obj'].enabled=True
    g['water_obj'].y=.55
    g['water']=100
    g['drop']((9,.505,-3.8))
    for setting in ('off','high'):
        g['settings']['relief']=setting
        g['apply_relief']()
        shot('bath-'+setting,(9.8,-4.48,12,4))
    shot('mirror',(9.8,-4.48,12,4))
    shot('pool',(8.12,-4.93,40,48))
    for r in g['bathroom'].passes:
        print(r.image.getName(),r.target.isActive(),r.cam.getPos(app.render))
        im=PNMImage()
        if r.target.getScreenshot(im): im.write(Filename.fromOsSpecific(str(folder/(r.image.getName()+'-rt.png'))))
    shot('mirror2',(9.45,-4.62,20,4))
    for level in (1,2,3):
        g['lighting'].level=level
        shot('quality'+str(level),(9.8,-4.48,12,4))
        # Looking at the mirror can cull both horizontal surfaces.
        shot('water-quality'+str(level),(8.12,-4.93,40,48))
        assert all(r.count for r in g['bathroom'].passes)
    g['ice']()
    shot('ice',(0,-7,0,4))
    assert not any(r.target.isActive() for r in g['bathroom'].passes)
    print('Render PASS')

