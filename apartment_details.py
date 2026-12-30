
"""Small props and continuous motion anchored to the compact apartment."""
import math
from ursina import Entity, color
from functools import partial
Entity=partial(Entity,add_to_scene_entities=False)


class ApartmentDetails:
    def __init__(self, world):
        self.time = 0.0
        self.fan = Entity(parent=world, position=(-9, 2.23, 6.76))
        for i in range(4):
            Entity(parent=self.fan, model='cube', scale=(.30, .045, .025),
                   position=(0, 0, -.015), rotation_z=i*45,
                   color=color.rgb32(79, 88, 91))
        self.keys = Entity(parent=world, position=(3.28, 1.69, -6.1))
        for i in range(3):
            Entity(parent=self.keys, model='cube', position=(0, -.13-i*.035, i*.085),
                   scale=(.025, .19, .022), color=color.rgb32(136, 147, 153))
            Entity(parent=self.keys, model='cube', position=(.025, -.23-i*.035, i*.085),
                   scale=(.07, .025, .022), color=color.rgb32(136, 147, 153))
        self.mobile = Entity(parent=world, position=(-6.5, 2.35, 6.6))
        Entity(parent=self.mobile, model='cube', y=-.13, scale=(.012,.26,.012),
               color=color.rgb32(83, 95, 100))
        for i in range(3):
            Entity(parent=self.mobile, model='cube', position=((i-1)*.16,-.32,0),
                   scale=(.035,.19,.035), color=color.rgb32(109,123,131))
        self.curtains = []
        for i in range(6):
            self.curtains.append(Entity(parent=world, model='cube',
                                       position=(-.72+i*.10, 1.98, 7.72),
                                       scale=(.09,1.15,.025), color=color.rgb32(52+i*3,58+i*3,63+i*3)))
        self.float = Entity(parent=world, model='sphere', position=(9.45,.48,-3.85),
                            scale=(.08,.035,.08), color=color.rgb32(115,142,152), enabled=False)
        # Stationary details stay against walls and do not add route collisions.
        for x in (-10.8, -5.15):
            for z in (1.3, 6.7):
                Entity(parent=world, model='cube', position=(x,.19,z),
                       scale=(.025,.10,.14), color=color.rgb32(101,103,99))
        for i in range(4):
            Entity(parent=world, model='cube', position=(7.5+i*.19,.07,7.3),
                   scale=(.14,.14+i*.035,.22), rotation_y=i*7,
                   color=color.rgb32(57+i*9,66+i*6,72+i*4))
        for i in range(5):
            Entity(parent=world, model='cube', position=(8.8,1.05,-5.7+i*.20),
                   scale=(.035,.022,.13), color=color.rgb32(119,125,123))

    def update(self, dt, water, surface_y):
        self.time += dt
        t = self.time
        self.fan.rotation_z = t*310 % 360
        self.keys.rotation_x = 7*math.sin(t*1.7)
        self.keys.rotation_z = 4*math.sin(t*1.1)
        self.mobile.rotation_y = 12*math.sin(t*.8)
        self.mobile.rotation_z = 5*math.sin(t*1.3)
        for i, curtain in enumerate(self.curtains):
            curtain.rotation_x = 2.8*math.sin(t*1.1+i*.35)
            curtain.z = 7.72 + .026*math.sin(t*1.1+i*.4)
        self.float.enabled = water > 10
        self.float.y = surface_y+.008+.005*math.sin(t*2.1)
        self.float.rotation_z = 4*math.sin(t*1.7)
