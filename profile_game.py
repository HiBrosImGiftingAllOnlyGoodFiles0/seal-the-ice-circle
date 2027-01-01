"""Real Panda3D offscreen render and controller timing. Use main.py --smoke-test --bench."""
import time as timer, statistics, os
from pathlib import Path
from panda3d.core import ClockObject, Filename
import ursina

def run(g):
    app=g['app']
    app._update.__globals__['__main__'].update=g['update']
    if '--fast' in __import__('sys').argv:g['settings']['fps']=165
    clock=ClockObject.getGlobalClock()
    print('GPU',app.win.getGsg().getDriverRenderer(),app.win.getXSize(),app.win.getYSize(),flush=True)
    # No OS pointer exists on an offscreen render target.
    ursina.mouse.update=lambda:None
    ursina.mouse.velocity=ursina.Vec2(0,0)
    def bench(name):
        for i in range(12):
            app._update()
            g['bathroom'].tick()
            app.graphicsEngine.renderFrame()
        import cProfile, pstats
        profile=name=='moving' and '--profile' in __import__('sys').argv
        if profile:
            prof=cProfile.Profile()
            prof.enable()
        times=[]; cpu=[]; prev=clock.getFrameCount()
        start=timer.perf_counter()
        while len(times)<180 and timer.perf_counter()-start<4:
            if name=='moving':
                g['player'].rotation_y=15+14*__import__('math').sin(len(times)*.036)
            a=timer.perf_counter()
            app._update()
            cpu.append((timer.perf_counter()-a)*1000)
            g['bathroom'].tick()
            app.graphicsEngine.renderFrame()
            times.append(timer.perf_counter())
        app.graphicsEngine.syncFrame()
        if profile:
            prof.disable()
            pstats.Stats(prof).strip_dirs().sort_stats('cumulative').print_stats(30)
        ms=(timer.perf_counter()-start)*1000/len(times)
        print(name,clock.getFrameCount()-prev,'engine ticks',len(times),'frames',round(1000/ms,2),'fps',round(ms,2),'ms',round(statistics.mean(cpu),3),'ms update',len(ursina.scene.entities),'entities',g['world'].findAllMatches('**/+GeomNode').getNumPaths(),'nodes',flush=True)
        if os.getenv('SEAL_SCREENSHOTS'):
            app.win.getScreenshot().write(Filename.fromOsSpecific(str(Path(os.environ['SEAL_SCREENSHOTS'])/(name+'.png'))))
    bench('menu')
    g['start_game']()
    g['teleport']((.68,.05,4.18))
    g['player'].rotation_y=-20
    g['player'].camera_pivot.rotation_x=9
    bench('room')
    g['teleport']((9.6,.01,-4.6))
    g['player'].rotation_y=15
    g['player'].camera_pivot.rotation_x=20
    g['setphase']('pet')
    g['water_obj'].enabled=True
    g['water_obj'].y=.55
    g['water']=100
    g['drop']((9,.505,-3.8))
    bench('reflections')
    print('Reflection widths and renders', [(r.target.getXSize(),r.count) for r in g['bathroom'].passes])
    bench('moving')
    g['teleport']((8.12,.01,-4.93))
    g['player'].rotation_y=40
    g['player'].camera_pivot.rotation_x=48
    bench('pool')
    print('After pool view:',[(r.image.getName(),r.count) for r in g['bathroom'].passes])
    g['ice']()
    bench('ice')
    g['begin_aftermath']()
    g['teleport']((.68,.05,4.18))
    g['player'].rotation_y=-20
    g['player'].camera_pivot.rotation_x=9
    g['aftermath'].age=9
    bench('fire')
    g['teleport']((5.1,.01,-1.1))
    g['player'].rotation_y=144
    bench('breaker')
    g['aftermath'].leave_house()
    bench('yard')

