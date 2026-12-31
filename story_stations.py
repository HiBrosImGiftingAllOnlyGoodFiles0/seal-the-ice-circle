
"""Interactive story stations for the 0.4.0 chapter sequence."""
from ursina import Entity, Text, Button, Func, camera, color, destroy, mouse, time

STATIONS = {
    'radio': ('A VOICE BETWEEN CHANNELS', (-.9, 0, 1.19), 'window', 'Tune the television receiver.'),
    'valves': ('THREE PIPES', (9.97, 0, -4.05), 'fill', 'Balance the bath valves.'),
    'mirror': ('THE MIRROR REMEMBERS', (8.25, 0, -2.65), 'pet', 'Repeat the reflection.'),
    'chain': ('THE FOUR RINGS', (5, 0, -7.8), 'portal', 'Release the front door chain.'),
    'route': ('UNDER THE ICE', (0, 0, 15), 'follow', 'Read the ice markers beside the seal.'),
    'circle': ('SIX WITNESSES', (0, 0, 30), None, 'Arrange the witnesses at the circle.'),
}
WORDS = ('MOON', 'DOOR', 'EYE', 'WAVE')
MEMORIES = ((0, 2, 1),)
RADIO_TARGETS = (4, 8)
ECHO_TARGETS = (6, 4)
CIRCLE_ORDER = (0, 3, 4, 2, 1, 5)
SAFE_ROUTE = (30, 24, 25, 26, 20, 14, 13, 7, 8, 9, 10, 16, 17, 11, 5)
PHRASES = ('You brought it home.', 'It learned your voice.', 'The water kept the memory.',
           'The circle took it back.', 'You returned alone.', 'Now open the door.', 'Let it choose.')
SHUFFLED_PHRASES = (3, 0, 5, 2, 6, 1, 4)


class StoryStations(Entity):
    def __init__(self, game):
        super().__init__()
        self.game = game
        self.panel = Entity(parent=camera.ui, enabled=False, z=-.6)
        Entity(parent=self.panel, model='quad', scale=(6, 3),
               color=color.rgb32(3, 8, 13), z=.2)
        self.title = Text(parent=self.panel, origin=(0, 0), y=.425, scale=1.4)
        self.instructions = Text(parent=self.panel, origin=(0, 0), y=.34, scale=.85)
        self.status = Text(parent=self.panel, origin=(0, 0), y=-.26, scale=.85,
                           color=color.rgb32(151, 201, 211))
        self.clue = Text(parent=self.panel, origin=(0, 0), y=-.34, scale=.75)
        Button(parent=self.panel, text='BACK  /  ESC', y=-.425, scale=(.22, .045),
               on_click=self.close)
        self.controls = Entity(parent=self.panel)
        self.key = None
        self.states = {}
        self.completed = set()
        self.playback = None
        self.home_props = {}
        self.feedback = ''
        self.reveal_hint = False

    def decorate_home(self):
        g = self.game
        world = g['world']
        self.home_props = {}
        valves = []
        for i in range(3):
            valve = Entity(parent=world, position=(9.56+i*.42, .84, -5.56))
            Entity(parent=valve, model='cube', scale=(.065, .38, .065),
                   color=color.rgb32(72, 89, 92), rotation_z=90)
            Entity(parent=valve, model='cube', scale=(.065, .38, .065),
                   color=color.rgb32(72, 89, 92))
            valves.append(valve)
        self.home_props['valves'] = valves
        if 'return' in g['visited'] or g['phase'] in ('circle', 'quest_circle'):
            g['horror']['picture'].rotation_z = -20
            g['horror']['cup'].color = color.rgb32(120, 44, 44)

    def apply_world_change(self, key):
        g = self.game
        if key == 'power':
            for lamp in self.home_props.get('power', []):
                lamp.color = color.rgb32(123, 165, 153)
            g['dark'] = .4
        elif key == 'radio':
            g['horror']['tv'].color = color.rgb32(74, 97, 102)
        elif key == 'valves':
            for valve, value in zip(self.home_props.get('valves', []), (2, 1, 3)):
                valve.rotation_z = value * 35
        elif key == 'mirror':
            g['dark'] = .65
            g['horror']['reflection'].enabled = False

    def reset(self):
        self.close()
        self.states.clear()
        self.completed.clear()
        self.key = None

    def current_key(self):
        phase = self.game['phase']
        return phase[6:] if phase.startswith('quest_') else None

    def prompt(self):
        key = self.current_key()
        if key and self.game['reachable'](STATIONS[key][1], 2.4):
            return 'E', STATIONS[key][0].capitalize()
        return None

    def open(self):
        key = self.current_key()
        if not key or key in self.completed:
            return
        self.key = key
        if key not in self.states:
            self.states[key] = self.initial_state(key)
        self.feedback = ''
        self.reveal_hint = True
        self.panel.enabled = True
        mouse.locked = False
        self.game['player'].cursor.enabled = False
        self.game['apply_audio_mix']()
        self.draw()

    def close(self):
        if not self.panel.enabled:
            return
        self.panel.enabled = False
        self.playback = None
        mouse.locked = True
        self.game['player'].cursor.enabled = True
        self.game['apply_audio_mix']()

    def initial_state(self, key):
        if key == 'power':
            return {'lights': [1,0,1,0,1,0,1,0,1], 'moves': 0}
        if key == 'radio':
            return {'dial': RADIO_TARGETS[0]-1, 'round': 0}
        if key == 'valves':
            return {'valves': [0, 0, 0]}
        if key == 'mirror':
            return {'round': 0, 'input': []}
        if key == 'chain':
            return {'rings': [0, 2, 1, 6]}
        if key == 'route':
            return {'path': [30]}
        if key == 'circle':
            return {'input': []}
        if key == 'changes':
            return {'round': 0, 'found': set()}
        if key == 'message':
            return {'input': []}
        return {'round': 0, 'dial': ECHO_TARGETS[0]-2}

    def button(self, text, x, y, index, width=.19, height=.07, tint=None):
        button = Button(parent=self.controls, text=text, x=x, y=y,
                        scale=(width, height), color=tint or color.rgb32(38, 54, 65),
                        on_click=Func(self.press, index))
        button.text_entity.scale *= .76 if height < .065 else .9
        return button

    def draw(self):
        self.game['dispose_tree'](self.controls)
        self.controls = Entity(parent=self.panel)
        self.title.text = STATIONS[self.key][0]
        self.status.text = self.feedback
        self.clue.text = ''
        state = self.states[self.key]
        getattr(self, 'draw_' + self.key)(state)
        Button(parent=self.controls, text='HINT', x=.55, y=-.425,
               scale=(.18, .045), on_click=self.hint)
        if self.reveal_hint:
            self.clue.text = self.hint_text()

    def hint(self):
        self.reveal_hint = True
        self.clue.text = self.hint_text()

    def hint_text(self):
        state = self.states[self.key]
        if self.key == 'power':
            return 'Only the bright ON buttons need pressing. Dark cells stay off.'
        if self.key == 'radio':
            return 'Required frequency  ' + str(64+RADIO_TARGETS[state['round']]*2) + '.0 MHz'
        if self.key == 'valves':
            return 'Set A=2, B=1, C=3, then press OPEN WATER.'
        if self.key == 'mirror':
            sequence = MEMORIES[state['round']]
            return 'Order  ' + ' / '.join(WORDS[i] for i in sequence) + '\nNext  ' + WORDS[sequence[len(state['input'])]]
        if self.key == 'chain':
            return 'Code  0 2 1 7. Set the final ring to 7, then RELEASE.'
        if self.key == 'route':
            return 'Next safe tile  ' + str(SAFE_ROUTE[len(state['path'])]+1) + '. Tiles are numbered by rows.'
        if self.key == 'circle':
            return 'Next  ' + ('MOON','EYE','WAVE','HAND','DOOR','SEAL')[CIRCLE_ORDER[len(state['input'])]]
        if self.key == 'changes':
            return 'Changed objects  CLOCK / CUP / PHOTO'
        if self.key == 'message':
            return 'Choose fragment  ' + str(len(state['input'])+1)
        return 'Turn to  ' + str(ECHO_TARGETS[state['round']]*30) + ' deg, then ANSWER.'

    def complete(self):
        key = self.key
        self.completed.add(key)
        self.apply_world_change(key)
        self.close()
        g = self.game
        if key == 'circle':
            g['begin_aftermath']()
            return
        else:
            g['setphase'](STATIONS[key][2])
        g['sound']('rustle')
        g['announce']({
            'power': 'The lamp wakes. A note waits beneath the television.',
            'radio': 'A voice: the windows were never meant to open.',
            'valves': 'The pressure settles. Look at the mirror.',
            'mirror': 'The reflection moves a moment after you do.',
            'chain': 'The chain drops into the water.',
            'route': 'The markers light up. The seal trusts you to follow.',
            'circle': 'Six witnesses. One empty place.',
            'changes': 'The room remembers someone who has already left.',
            'message': 'You can open the door now.',
            'echoes': 'The answer comes from inside the leaves.',
        }[key], 7)

    def press(self, index):
        if not self.panel.enabled or self.playback is not None:
            return
        self.feedback = ''
        getattr(self, 'press_' + self.key)(index, self.states[self.key])
        if self.panel.enabled:
            self.draw()

    def draw_power(self, state):
        self.instructions.text = 'Click the five glowing lights. Each button controls only its own light.'
        for i, value in enumerate(state['lights']):
            self.button('ON' if value else '--', (i%3-1)*.16, .17-(i//3)*.12, i,
                        .13, .09, color.rgb32(107, 161, 170) if value else color.rgb32(21, 29, 36))
        self.status.text = self.feedback or f"Switches pressed  {state['moves']}"
        self.button('RESET', .48, -.05, 9, .18)

    def press_power(self, index, state):
        if index == 9:
            self.states['power'] = self.initial_state('power')
            return
        if not state['lights'][index]:
            return
        state['lights'][index] = 0
        state['moves'] += 1
        if not any(state['lights']):
            self.complete()

    def draw_radio(self, state):
        round_index = state['round']
        target = RADIO_TARGETS[round_index]
        frequency = 64 + state['dial']*2
        self.instructions.text = f'Transmission {round_index+1}/2. Recover the two parts of the warning.'
        self.button('-', -.29, .13, -1, .1)
        self.button('+', .29, .13, 1, .1)
        Text(parent=self.controls, origin=(0, 0), text=f'{frequency}.0 MHz', y=.13, scale=1.7)
        signal = max(0, 10-abs(target-state['dial'])*2)
        Text(parent=self.controls, origin=(0, 0), text='SIGNAL  '+('|'*signal), y=.01)
        self.button('LISTEN', 0, -.12, 0, .28)
        self.clue.text = f'Carrier note  {64+target*2}.0 MHz. Fine tune until the bars are full.'

    def press_radio(self, index, state):
        if index:
            state['dial'] = (state['dial']+index)%20
        elif state['dial'] == RADIO_TARGETS[state['round']]:
            state['round'] += 1
            if state['round'] == len(RADIO_TARGETS):
                self.complete()
            else:
                state['dial'] = RADIO_TARGETS[state['round']]-1
                self.feedback = 'Do not trust the reflection.'
        else:
            self.feedback = 'Only static. The signal is too weak.'

    def draw_valves(self, state):
        self.instructions.text = 'Turn three valves until the pressure gauges read 5 / 7 / 5.'
        a,b,c = state['valves']
        for i,value in enumerate((a,b,c)):
            self.button(f'{chr(65+i)}   {value}', (i-1)*.25, .12, i, .20, .12)
        Text(parent=self.controls, origin=(0,0), y=-.04,
             text=f'GAUGES     {2*a+b}  /  {b+2*c}  /  {a+c}')
        self.clue.text = 'Pipe diagram    LEFT = 2A+B    MIDDLE = B+2C    RIGHT = A+C'
        self.button('OPEN WATER', 0, -.15, 3, .30)

    def press_valves(self, index, state):
        if index < 3:
            state['valves'][index] = (state['valves'][index]+1)%5
        elif state['valves'] == [2,1,3]:
            self.complete()
        else:
            self.feedback = 'The pipes hammer. Balance all three gauges before opening.'

    def draw_mirror(self, state):
        self.instructions.text = 'WATCH the three symbols, then repeat. The order stays in the hint.'
        for i,word in enumerate(WORDS):
            self.button(word, (i-1.5)*.22, .05, i, .19, .10)
        self.button('WATCH', 0, .21, 4, .24)
        self.status.text = self.feedback or ('Your reflection  '+ ' / '.join(WORDS[i] for i in state['input']))

    def press_mirror(self, index, state):
        if index == 4:
            self.playback = 0.0
            self.draw()
            return
        expected = MEMORIES[state['round']]
        if index != expected[len(state['input'])]:
            self.feedback = 'Not that symbol. Your previous answers are safe.'
            return
        state['input'].append(index)
        if len(state['input']) == len(expected):
            state['round'] += 1
            state['input'] = []
            if state['round'] == len(MEMORIES):
                self.complete()
            else:
                self.feedback = 'The reflection changes. Watch the next pattern.'

    def update(self):
        if not self.panel.enabled or self.playback is None:
            return
        if self.game['pause_panel'].enabled or self.game['options'].enabled:
            return
        self.playback += min(time.dt, .1)
        pattern = MEMORIES[self.states['mirror']['round']]
        step = int(self.playback/.65)
        if step >= len(pattern):
            self.playback = None
            self.status.text = 'Your turn.'
        else:
            visible = self.playback% .65 < .46
            self.status.text = WORDS[pattern[step]] if visible else '...'

    def draw_chain(self, state):
        self.instructions.text = 'The chain has four numbered rings. The answer woke you up.'
        for i,value in enumerate(state['rings']):
            self.button(str(value), (i-1.5)*.17, .09, i, .13, .16)
        self.button('RELEASE', 0, -.14, 4, .28)
        self.clue.text = 'Scratched into the lock    H H : M M'

    def press_chain(self, index, state):
        if index < 4:
            state['rings'][index] = (state['rings'][index]+1)%10
        elif state['rings'] == [0,2,1,7]:
            self.complete()
        else:
            self.feedback = 'The chain pulls tighter. Remember the first clock.'

    def draw_route(self, state):
        self.instructions.text = 'Trace connected safe ice from START to EXIT. Diagonals break the line.'
        for i in range(36):
            label = str(i+1) if i in SAFE_ROUTE else 'x'
            if i in state['path']:
                label = 'o'
            if i == 30:
                label = 'START'
            if i == 5:
                label = 'EXIT'
            self.button(label, (i%6-2.5)*.105, .23-(i//6)*.075, i, .09, .06,
                        color.rgb32(63,108,121) if i in state['path'] else None)
        self.status.text = self.feedback or f"Safe tiles  {len(state['path'])} / {len(SAFE_ROUTE)}"
        self.button('RESET', .48, -.08, 36, .17)

    def press_route(self, index, state):
        if index == 36:
            state['path'] = [30]
            return
        current = state['path'][-1]
        if index in state['path']:
            self.feedback = 'Already marked. Choose the next tile.'
            return
        if abs(index//6-current//6)+abs(index%6-current%6) != 1 or index not in SAFE_ROUTE:
            self.feedback = 'Cracked ice. Your route is safe; choose another adjacent tile.'
            return
        state['path'].append(index)
        if index == 5:
            self.complete()

    def draw_circle(self, state):
        names = ('MOON','EYE','WAVE','HAND','DOOR','SEAL')
        self.instructions.text = 'Wake the six witnesses in the order written on the ice.'
        for i,name in enumerate(names):
            self.button(name, (i%3-1)*.25, .15-(i//3)*.15, i, .21, .09)
        self.status.text = self.feedback or 'Awake  '+str(len(state['input']))+' / 6'
        self.clue.text = 'MOON > HAND   /   DOOR > WAVE   /   EYE > SEAL\nHAND > DOOR   /   WAVE > EYE'

    def press_circle(self, index, state):
        order = CIRCLE_ORDER
        if index != order[len(state['input'])]:
            self.feedback = 'Not this witness. Follow the order in the hint.'
            return
        state['input'].append(index)
        if len(state['input']) == 6:
            self.complete()

    def draw_changes(self, state):
        objects = ('CLOCK','LAMP','WINDOW','CUP','PHOTO','CHAIR','TV','DOOR')
        original = ('2:17','ON','BLACK','WHITE','STRAIGHT','EMPTY','STATIC','CLOSED')
        altered = (('8:88','ON','BLACK','RED','TILTED','EMPTY','STATIC','CLOSED'),
                   ('2:17','OFF','WHITE','WHITE','STRAIGHT','EMPTY','SILENT','CLOSED'))[state['round']]
        self.instructions.text = 'Mark three changed objects. Correct answers stay highlighted.'
        Text(parent=self.controls, origin=(0,0), y=.245, text='REMEMBERED                 NOW', scale=.85)
        for i,(name,before,after) in enumerate(zip(objects, original, altered)):
            y = .185-i*.049
            Text(parent=self.controls, text=f'{name}  {before}', x=-.43, y=y, scale=.78)
            self.button(name+'  '+after, .24, y-.008, i, .38, .042,
                        color.rgb32(56,116,116) if i in state['found'] else None)
        self.status.text = self.feedback or f"Changes found  {len(state['found'])} / 3"

    def press_changes(self, index, state):
        answers = ({0,3,4}, {1,2,6})[state['round']]
        if index not in answers:
            self.feedback = 'That memory is unchanged. Compare the two columns.'
        else:
            state['found'].add(index)
            if state['found'] == answers:
                state['round'] += 1
                state['found'] = set()
                if state['round'] == 1:
                    self.complete()

    def draw_message(self, state):
        self.instructions.text = 'Put the fragments in story order. Start with bringing the seal home.'
        for i,fragment in enumerate(SHUFFLED_PHRASES):
            used = fragment in state['input']
            self.button(str(fragment+1)+'. '+PHRASES[fragment], 0, .22-i*.057, i, .68, .047,
                        color.rgb32(27,71,76) if used else None)
        self.status.text = self.feedback or f"Fragments restored  {len(state['input'])} / 7"

    def press_message(self, index, state):
        fragment = SHUFFLED_PHRASES[index]
        if fragment in state['input']:
            return
        if fragment != len(state['input']):
            self.feedback = 'That happened later. Choose the next part of your journey.'
        else:
            state['input'].append(fragment)
            if len(state['input']) == 7:
                self.complete()

    def draw_echoes(self, state):
        self.instructions.text = f"Echo {state['round']+1}/2. Turn toward the strongest reply, then ANSWER."
        targets = ECHO_TARGETS
        difference = abs(state['dial']-targets[state['round']])
        strength = max(0, 6-min(difference,12-difference))
        self.button('-', -.28, .12, -1, .1)
        self.button('+', .28, .12, 1, .1)
        Text(parent=self.controls, origin=(0,0), y=.12, text=f"DIRECTION {state['dial']*30:03} deg")
        Text(parent=self.controls, origin=(0,0), y=0, text='REPLY  '+('|'*strength))
        self.button('ANSWER', 0, -.14, 0, .3)
        self.clue.text = 'Listen for the strongest reply. It changes direction each time.'

    def press_echoes(self, index, state):
        if index:
            state['dial'] = (state['dial']+index)%12
        elif state['dial'] == ECHO_TARGETS[state['round']]:
            state['round'] += 1
            if state['round'] == len(ECHO_TARGETS):
                self.complete()
            else:
                state['dial'] = ECHO_TARGETS[state['round']]-2
                self.feedback = 'A different voice answers from another direction.'
        else:
            self.feedback = 'The street swallows your voice. Turn toward a stronger reply.'
