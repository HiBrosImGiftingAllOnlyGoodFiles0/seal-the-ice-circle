"""Offscreen story regression. All interaction tests dispatch through the main input handler."""
from pathlib import Path
import os
import ursina
from panda3d.core import Filename

def run_second(g,from_story=False):
    app=g['app'];ep=g['morning'];inp=g['input'];dest=os.getenv('SEAL_SCREENSHOTS')
    def snap(name):
        g['present']()
        for _ in range(2):
            g['bathroom'].tick()
            app.graphicsEngine.renderFrame()
        if dest:app.win.getScreenshot().write(Filename.fromOsSpecific(str(Path(dest)/(name+'.png'))))
    def wait(t):
        for i in range(round(t*10)):
            ursina.time.dt=.1
            g['update']()
    def expect(p):
        assert g['phase']==p,(g['phase'],p,g['elapsed'])
    def at(pos):
        g['player'].position=g['home_pos'](pos)
        wait(.1)
    if not from_story:
        ep.begin(True)
    else:wait(2.6)
    for i,ending in enumerate(('sand','untilted','dawn','echo')):
        if i:inp('r')
        wait(2.)
        expect('charge')
        if i==0:
            snap('night')
            inp('escape');assert not ep.choice.enabled
            wait(.5);inp('escape')
            assert ep.choice.enabled and not g['player'].enabled
        inp('2' if i==1 else '1')
        wait(2.2);expect('rest')
        assert ep.bed.wire.enabled==(i==1)
        snap('bed'+str(i))
        inp('e');wait(3.1)
        if i==1:snap('battery')
        wait(3.8)
        if i==1:
            expect('fire_exit')
            assert g['aftermath'].repeat and not g['ruined'] and g['player'].enabled
            at((-5.75,0,4));inp('e');assert g['bedroom_door_open']
            at((4.9,0,-1.3));wait(1.1);snap('repeat-fire')
            assert g['aftermath'].collapse.breaker.stunned
            wait(.95);assert g['player'].speed<.63
            at((5,0,-6.6));wait(2.3)
            expect('drawer');assert g['ruined'] and not g['aftermath']
            snap('ash')
            inp('e');expect('screen')
            inp('e');expect('screen')
            at((-.85,0,2.35));inp('e');expect('shelf')
            at((4.09,0,5.14));g['player'].rotation_y=0;g['player'].camera_pivot.rotation_x=-6
            snap('shelf');inp('e');expect('ruby')
            wait(3.5);snap('ruby');wait(5.5)
        else:
            expect('again');inp('e');expect('read')
            at((-.85,0,5.86));inp('t');expect('glass')
            inp('e');expect('glass')
            at((7,0,6.16))
            if not i:
                inp('e');expect('peel')
                wait(.4);snap('sheet');wait(1.96);snap('paper')
                wait(4.3);snap('fold');wait(2.3);expect('drift')
                wait(1.35);snap('void')
                wait(4.6);snap('hand')
                wait(2.5);snap('grains')
                wait(4.6)
            else:
                inp('f');expect('carry_boat')
                at((5,0,-6.3));inp('e');expect('coast')
                wait(2.2);snap('coast')
                if ending=='echo':
                    inp('f');expect('crossing')
                    inp('e');assert ep.crossing.i==0
                    for j,keys in enumerate(['a','dd','a']):
                        for key in keys:inp(key)
                        wait(4);snap('bay'+str(j));inp('e');assert ep.crossing.i==j+1
                    wait(4);snap('kin');wait(5)
                else:
                    inp('e');expect('release')
                    wait(5);snap('sun');wait(6)
        expect('end')
        assert ep.result==ending and not ep.shore
        snap('end_'+ending)
        print('ENDING PASS',ending,flush=True)
    if not from_story:
        inp('escape')
        assert g['menu'].enabled and not g['ruined']
        inp('r');wait(2.);expect('charge')
        print('CHECKPOINT PASS',flush=True)

