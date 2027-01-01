"""Offscreen regression test for the game's real Ursina scene and story."""
from pathlib import Path
def run_smoke(g):
    from ursina import Vec3
    app=g['app']
    def render():
        for _ in range(4):
            g['bathroom'].tick()
            app.graphicsEngine.renderFrame()
    def snapshot(name, pos=None, angle=0, pitch=0):
        import os
        folder=os.environ.get('SEAL_SCREENSHOTS')
        if not folder: return
        if pos is not None:
            g['player'].position=g['home_pos'](pos)
            g['player'].rotation_y=angle
            g['player'].camera_pivot.rotation_x=pitch
        g['shade'].color=(0,0,0,0)
        g['frost'].color=(1,1,1,0)
        if g['lens_active']:
            g['camera'].set_shader_input('desaturate',.18 if g['phase']=='fire_exit' else .24 if g['night'] else .14)
        g['present']()
        render()
        from panda3d.core import Filename
        app.win.getScreenshot().write(Filename.fromOsSpecific(str(Path(folder)/(name+'.png'))))
    def step(p,pos=None,key='e'):
        g['setphase'](p)
        if pos: g['player'].position=g['home_pos'](pos)
        g['input'](key)
        return g['phase']
    def solve_station():
        from story_stations import STATIONS, RADIO_TARGETS, MEMORIES, SAFE_ROUTE, SHUFFLED_PHRASES, ECHO_TARGETS
        station = g['stations']
        key = station.current_key()
        g['player'].position = g['home_pos'](STATIONS[key][1])
        assert station.prompt() is not None, ('unreachable station', key)
        g['input']('e')
        assert station.panel.enabled, ('station did not open', key)
        snapshot('station-'+key)
        # Back preserves the puzzle. Interacting again opens the same station.
        g['input']('escape')
        assert not station.panel.enabled
        g['input']('e')
        def press(index):
            station.press(index)
        state = station.states[key]
        if key == 'power':
            press(1)
            assert state['lights'][1] == 0
            for i in (0,2,4,6,8): press(i)
        elif key == 'radio':
            press(0)
            assert station.panel.enabled and state['round'] == 0
            for target in RADIO_TARGETS:
                while state['dial'] != target: press(1)
                press(0)
        elif key == 'valves':
            press(3)
            assert station.panel.enabled
            for index,count in enumerate((2,1,3)):
                for _ in range(count): press(index)
            press(3)
        elif key == 'mirror':
            for pattern in MEMORIES:
                press(4)
                import ursina
                ursina.time.dt = .1
                while station.playback is not None:
                    station.update()
                press(pattern[0])
                press((pattern[1]+1)%4)
                assert state['input'] == [pattern[0]]
                for index in pattern[1:]: press(index)
        elif key == 'chain':
            press(4)
            assert station.panel.enabled
            for index,target in enumerate((0,2,1,7)):
                while state['rings'][index] != target: press(index)
            press(4)
        elif key == 'route':
            press(0)
            assert state['path'] == [30]
            press(SAFE_ROUTE[1])
            press(0)
            assert state['path'] == [30, SAFE_ROUTE[1]]
            for index in SAFE_ROUTE[2:]: press(index)
        elif key == 'circle':
            press(2)
            assert not state['input']
            for index in (0,3,4,2,1,5): press(index)
        elif key == 'changes':
            press(7)
            assert not state['found']
            for index in (0,3,4): press(index)
        elif key == 'message':
            press(0)
            assert not state['input']
            for fragment in range(7): press(SHUFFLED_PHRASES.index(fragment))
        elif key == 'echoes':
            press(0)
            assert state['round'] == 0
            for target in ECHO_TARGETS:
                while state['dial'] != target: press(1)
                press(0)
        assert not station.panel.enabled and key in station.completed, ('station not completed', key)
        print('STATION PASS:', key)

    def check(expected):
        if g['phase'].startswith('quest_'):
            solve_station()
        assert g['phase']==expected,(g['phase'],expected)
    print('SMOKE home entities',len(g['world'].children))
    assert len(g['world'].children)>30
    # Each furniture mesh must be a distinct live NodePath.
    a,b=g['furniture_mesh'](),g['furniture_mesh']()
    assert a!=b
    # Door/route geometry: raycast against the real Panda3D collision tree.
    from ursina import raycast
    player=g['player']
    start=g['home_pos']((-6.2,1,4))
    assert raycast(start,Vec3(1,0,0),distance=1.15,traverse_target=g['world']).hit
    assert g['desktop'].polar.root.enabled and g['world'].is_hidden()
    snapshot('main-menu')
    g['input']('down arrow')
    assert g['desktop'].index==1
    g['input']('up arrow')
    g['input']('enter'); render()
    assert not g['menu'].enabled and player.enabled
    assert not g['desktop'].polar.root.enabled and not g['world'].is_hidden()
    assert g['settings']['footsteps']=='auto'
    from tempfile import TemporaryDirectory
    from game_settings import load_settings
    from ursina import held_keys, time
    with TemporaryDirectory() as tmp:
        path=g['settings_path']
        g['settings_path']=Path(tmp)/'settings.json'
        original=g['sound']
        played=[]
        g['sound']=lambda name,*args:played.append(name)
        time.dt=1/60
        for mode in ('auto','on','off','auto'):
            assert g['settings']['footsteps']==mode
            player.position=g['home_pos']((-8.1,0,3.8))
            held_keys['w']=1
            player.rotation_y=90
            played.clear()
            for _ in range(32):player.update()
            held_keys['w']=0
            assert bool(played)==(mode=='on'),(mode,played)
            if mode=='auto' and g['settings_path'].exists():break
            g['change_option']('footsteps')
            assert load_settings(g['settings_path'])['footsteps']==g['settings']['footsteps']
        g['sound']=original;g['settings_path']=path
    print('SMOKE PASS: PC menu and footstep modes, default silent')
    player.position=g['home_pos']((-6.2,0,4))
    g['setphase']('letter')
    g['input']('e'); assert g['bedroom_door_open']
    g['setphase']('wake')
    assert not raycast(start,Vec3(1,0,0),distance=1.15,traverse_target=g['world']).hit
    # Corridor into kitchen, kitchen into hall, hall into bathroom.
    for a,b in [((-4.7,1,4),(-1.0,1,4)),((5,1,1),(5,1,-4)),((5,1,-4),(7.7,1,-4))]:
        aa,bb=g['home_pos'](a),g['home_pos'](b); d=bb-aa
        hit=raycast(aa,d.normalized(),distance=d.length(),traverse_target=g['world'])
        assert not hit.hit,('route blocked',a,b,hit.entity)
    print('SMOKE PASS: closed/open door collision and three clear connections')
    import ursina
    saved_dt = ursina.time.dt
    for start_pos, end_pos in [((-6.2,0,4),(-3,0,4)), ((-3,0,4),(0,0,4)),
                               ((5,0,1),(5,0,-4)), ((5,0,-4),(8,0,-4)), ((5,0,-4),(1,0,-4))]:
        start_point, end_point = g['home_pos'](start_pos), g['home_pos'](end_pos)
        direction = end_point - start_point
        player.position = start_point
        from math import atan2, degrees
        player.rotation_y = degrees(atan2(direction.x, direction.z))
        ursina.held_keys['w'] = 1
        ursina.time.dt = 1/60
        for _ in range(240):
            if (end_point-player.position).length() < .1:
                break
            player.update()
        ursina.held_keys['w'] = 0
        assert (end_point-player.position).length() < .15, ('compact route blocked', start_pos, end_pos, player.position)
    ursina.time.dt = saved_dt
    print('SMOKE PASS: actual controller movement through all compact doorways')
    player.position = g['home_pos']((6.5, 0, -1))
    assert g['near']((8, 0, -3.8), 5)
    assert not g['reachable']((8, 0, -3.8), 5)
    assert g['reachable']((5, 0, -4), 5)
    print('SMOKE PASS: interaction ray blocks walls and allows the open route')


    import ursina
    player.position=g['home_pos']((0,0,4))
    ursina.time.dt=.025
    g['update']()
    assert g['anomaly']>=0 and g['blade'].scale_x>1
    for _ in range(4): g['update']()
    assert g['anomaly'] == -1
    assert all(surface.shader == g['knife_shader'] for surface in g['blade'].children)
    assert g['anomaly']==-1 and g['blade'].scale==Vec3(1,1,1)
    print('SMOKE PASS: knife anomaly and reset')

    g['dark']=0; g['shade'].color=(0,0,0,0)
    snapshot('bedroom',(-8.8,.03,3.8),0,14)
    snapshot('kitchen',(1,.03,2.8),45,5)
    snapshot('washroom',(1.9,.03,-4),-90,18)
    snapshot('bath',(8.1,.03,-4.9),35,12)
    check('wake')
    step('wake'); check('letter')
    player.position=g['home_pos']((-.89,.03,5.31))
    g['update']()
    snapshot('letter-cabinet',(-.89,.03,5.31),0,36)
    assert g['floe_ui'].root.enabled
    step('letter',(-.9,0,6.2),'e'); assert not g['letter'].enabled; assert g['letter_panel'].enabled
    assert not player.cursor.enabled
    snapshot('paper-letter')
    g['update']()
    check('letter')
    g['input']('escape')
    assert player.cursor.enabled and not g['letter_panel'].enabled
    check('window')
    player.position = g['home_pos']((-.9, 0, 7.2))
    g['input']('t')
    assert not g['letter_panel'].enabled

    step('window', (7, 0, 7.5))
    check('find')
    step('find', (6.2, 0, 2.3))
    check('bath')
    assert g['carrying']
    step('bath', g['BATH_POS'])
    check('fill')

    # The bath can finish before or after the player checks the mirror.
    ursina.time.dt = .1
    for _ in range(69):
        g['update']()
    check('fill')
    assert g['water'] < g['BATH_FULL']
    for _ in range(2):
        g['update']()
    check('mirror')
    assert g['water'] == g['BATH_FULL']
    assert abs(g['water_obj'].y - g['BATH_WATER_HIGH']) < .0001
    snapshot('bath-filled', (8.1, .03, -4.9), 40, 42)
    snapshot('bath-mirror', (8.17,.01,-4.48),4,4)
    snapshot('wet-tiles', (7.95,.01,-3.27),135,45)
    player.position = g['home_pos'](g['MIRROR_ACTION'][1])
    assert g['nearby_action']() == ('E', 'Inspect the mirror')
    g['input']('e')
    check('pet')

    g['visited'].remove('mirror')
    g['stations'].completed.remove('mirror')
    g['stations'].states.pop('mirror')
    g['setphase']('fill')
    for _ in range(20):
        g['update']()
    g['input']('e')
    check('fill')
    assert g['elapsed'] > 1.9 and 'mirror' in g['visited']
    assert g['nearby_action']() is None
    for _ in range(51):
        g['update']()
    check('pet')

    step('pet', g['BATH_POS'])
    check('repick')
    step('repick', g['BATH_POS'])
    check('door')
    g['story_update'](.1)
    check('door')
    step('door', g['DOOR_POS'])
    check('portal')
    assert not g['nearby_action']() or g['player'].z>-4
    snapshot('drain',(8.43,.03,-4.31),80,48)
    step('portal',g['PORTAL_POS']); check('ice_drop'); render(); snapshot('ice',(0,0,-8),0,3)
    step('ice_drop'); check('follow')
    player.position = Vec3(0, 0, -8)
    from ice_encounter import GLITCH_DURATION
    ursina.time.dt = .01
    elapsed_on_ice = glitch_time = max_detour = 0.0
    crack_starts = glitch_starts = 0
    encounter = g['ice_encounter']
    jumps=0
    while g['phase'] in ('follow', 'quest_route') and elapsed_on_ice < 30:
        if g['storm'].leap.age is None:
            if any(0<edge-player.z<.72 for edge in (0,18,21)):
                player.rotation_y=0
                jumps+=1
                snapshot('jump'+str(jumps),(player.x,0,player.z),0,31)
                g['input']('space')
            else:
                player.z=min(28.7,player.z+player.speed*ursina.time.dt)
                player.x=1.71 if 6.5<player.z<10.5 else -1.46 if 23.6<player.z<27.6 else 0
        assert g['storm'].t is None,('unexpected dive',player.position)
        if g['phase'] == 'quest_route':
            solve_station()
            ursina.time.dt = .01
        previous_glitch = encounter.glitch.enabled
        previous_crack = encounter.crack.enabled
        previous_z = g['seal'].z
        g['update']()
        elapsed_on_ice += ursina.time.dt
        if encounter.seal_paused:
            assert previous_z == g['seal'].z
        if encounter.crack.enabled and not previous_crack:
            crack_starts += 1
        if encounter.glitch.enabled:
            glitch_time += ursina.time.dt
            if not previous_glitch:
                glitch_starts += 1
                snapshot('ice-glitch')
        max_detour = max(max_detour, g['seal'].x)
    check('circle')
    assert 15 <= elapsed_on_ice <= 30
    assert crack_starts == glitch_starts == 1
    assert abs(glitch_time - GLITCH_DURATION) <= ursina.time.dt / 2
    assert encounter.crack.enabled and not encounter.glitch.enabled
    assert max_detour > 3.6 and g['seal'].y<-.35 and all(s.z>30 and s.y<-.35 for s in g['family'])
    assert jumps==3
    assert len(g['family']) == 6
    g['update']()
    snapshot('witnesses',(0,.01,28.24),0,18)
    snapshot('horizon',(2.7,.01,26.0),22,0)
    render()
    print(f'SMOKE PASS: one crack, seal detour, one {glitch_time:.2f}s sky glitch, {elapsed_on_ice:.1f}s ice route')
    step('circle',(0,0,29.1))
    check('fire_exit')
    assert g['player'].speed == .875
    assert not g['seal'].enabled
    assert g['bedside_clock'].text == '8:88'
    assert 'power' not in g['stations'].completed
    player.position = g['home_pos']((0,0,4))
    ursina.time.dt = .025
    for _ in range(80):
        g['update']()
    ending = g['aftermath']
    fire=ending.fire
    assert len(fire.layers)==4 and len(fire.fuel)>36
    disaster=ending.collapse
    assert disaster.live and 0<g['fridge_set'].rotation_x<90
    assert g['crt_body'].rotation_x==-90
    snapshot('fridge-fall',(4.85,.03,3.74),132,22)
    player.position=g['home_pos']((5.2,.03,-.22))
    player.rotation_y=146
    for _ in range(14):g['update']()
    assert disaster.breaker.stunned
    snapshot('breaker-impact')
    for _ in range(15):g['update']()
    assert player.x<2.3 and g['shade'].color.a>.98
    for _ in range(44):g['update']()
    assert not disaster.breaker.stunned and player.speed<.63 and g['shade'].color.a<.4
    print('BREAKER PASS: impulse, blackout, recovery and slower escape')
    player.position=g['home_pos']((3.52,.03,-4))
    for _ in range(40):g['update']()
    assert fire.health==100 and fire.heat<.1
    for _ in range(220):g['update']()
    assert fire.heat>.6 and 0<fire.health<100, (fire.heat,fire.health)
    for _ in range(400):g['update']()
    assert fire.health==100 and player.x < -4
    assert g['crt_body'].rotation_x==-90 and g['fridge_set'].rotation_x==90
    assert g['cold_door'].rotation_y< -80 and all(e.parent==g['world'] for e,*_ in disaster.food)
    assert len(disaster.drops)==27 and all(abs(e.y-end.y)<.001 for e,_,end,*_ in disaster.drops)
    assert disaster.hall is not None and all(abs(e.rotation_x)<1 for e,_ in disaster.wires)
    assert disaster.breaker.lid.y < .06
    snapshot('fallen-tv',(-.94,.03,3.79),180,33)
    snapshot('fallen-fridge',(4.85,.03,3.74),132,22)
    snapshot('wires',(5,.03,.05),180,0)
    print('SMOKE PASS: fire, recovery, falling objects settle, fridge contents, hanging wires')
    player.position=g['home_pos']((0,0,4))
    g['update']()
    snapshot('burning-kitchen', (1,.03,3.2), 65, 8)
    g['bedroom_door_open'] = False
    player.position = g['home_pos']((-6.2,0,4))
    g['input']('e')
    assert g['bedroom_door_open']
    player.position = g['home_pos'](g['DOOR_POS'])
    g['update']()
    check('fall_grass')
    assert not player.enabled and player.speed == 1.75
    assert not g['night']
    render()
    snapshot('night-street')
    for _ in range(100):
        g['update']()
    check('seal_stars')
    assert abs(g['camera'].y - .17) < .001
    assert g['camera'].rotation_x < -80
    g['toggle_pause']()
    age = ending.age
    g['update']()
    assert ending.age == age
    g['toggle_pause']()
    assert not player.enabled
    for _ in range(420):
        g['update']()
    assert 'constellation' in g['visited']
    assert all((e.position-target).length() < .001
               for e,target in zip(ending.stars,ending.targets))
    snapshot('seal-constellation')
    assert g['nearby_action']() == ('E', 'Close your eyes')
    g['input']('e')
    check('blink')
    from second_test import run_second
    run_second(g,from_story=True)
    check('end')
    render()
    from story_stations import STATIONS
    assert g['stations'].completed == set(STATIONS)
    print('SMOKE PASS: no lamp task, burning return, half-speed exit, grass fall, constellation, ending')
    # Rebuild generated variant and animate to check its material meshes.
    g['settings']['seal']='generated'; g['apartment']()
    assert len(g['seal'].fins)==2 and len(g['seal'].tails)==2
    g['animate_seal'](.03)
    g['player'].enabled=True; g['credits'].enabled=False; g['shade'].color=(0,0,0,0)
    snapshot('seal',(6.2,.03,.85),0,48)
    render()
    print('SMOKE PASS: generated seal geometry and animation')

    g['finish_game']()
    g['input']('escape')
    assert g['menu'].enabled and not g['credits'].enabled
    assert g['desktop'].polar.root.enabled
    assert not g['stations'].states and not g['stations'].completed
    assert not g['visited'] and not g['audio_instances']
    g['start_game']()
    check('wake')
    before_audio = len(g['audio_instances'])
    g['start_game']()
    assert len(g['audio_instances']) == before_audio
    g['toggle_pause']()
    g['open_options']()
    assert all(a.volume == 0 for a in g['audio_instances'])
    g['close_options']()
    g['toggle_pause']()
    g['input']('e')
    check('letter')
    step('letter', (-.9, 0, 7.2), 't')
    assert g['letter_text'].text == g['translate'](g['FIRST_LETTER'])
    for audio in g['audio_instances'][:]:
        g['stop_sound'](audio)
    g['alarm'] = g['sound']('alarm', True)
    g['noise'] = g['sound']('rustle', True)
    g['ice']()
    assert g['alarm'] is None and g['noise'] is None and g['bath_sound'] is None
    assert g['wind'] in g['audio_instances']
    assert len(g['audio_instances']) == 2
    g['street']()
    assert len(g['audio_instances']) == 1 and g['wind'] in g['audio_instances']
    g['finish_game']()
    assert not g['audio_instances']
    print('SMOKE PASS: context prompts, letter modal, bath timing, replay')
    from tempfile import TemporaryDirectory
    from localization import translate
    from game_settings import load_settings
    original_path = g['settings_path']
    g['menu'].enabled = True
    g['open_options']()
    assert g['settings']['language'] == 'ru'
    assert g['option_buttons']['language'].text == 'ЯЗЫК: Русский'
    assert translate('Repeat the reflection.') == 'Повтори знаки в отражении.'
    snapshot('settings-russian')
    with TemporaryDirectory() as temporary:
        g['settings_path'] = Path(temporary) / 'settings.json'
        for expected in ('off','medium','high'):
            g['change_option']('relief')
            assert load_settings(g['settings_path'])['relief']==expected
        for expected in (165,60,120,144):
            g['change_option']('fps')
            assert load_settings(g['settings_path'])['fps']==expected
            assert g['active_cap']==60
        for expected in (1024,256,512):
            g['change_option']('textures')
            assert g['material']('oak').getXSize()==expected
            assert load_settings(g['settings_path'])['textures']==expected
            render()
        g['change_option']('language')
        assert g['settings']['language'] == 'en'
        assert g['option_buttons']['language'].text == 'LANGUAGE: English'
        assert load_settings(g['settings_path'])['language'] == 'en'
        g['change_option']('language')
        assert g['option_buttons']['language'].text == 'ЯЗЫК: Русский'
        assert load_settings(g['settings_path'])['language'] == 'ru'
    g['settings_path'] = original_path
    g['close_options']()
    print('SMOKE PASS: Russian default, live language switch, persistence, 2x knife speed')

