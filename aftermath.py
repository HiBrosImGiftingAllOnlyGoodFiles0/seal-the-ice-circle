
"""Burning return, a physical fall into the grass, and a seal constellation."""
import math
import random
from ursina import Entity, Mesh, Vec3, color, camera, mouse, lerp
from visual_materials import exterior_shader
from inferno import Inferno
from functools import partial
Entity=partial(Entity,add_to_scene_entities=False)


class Aftermath:
    def __init__(self, game):
        self.g = game
        self.age = 0.0
        self.repeat=False
        self.saved_speed = game['player'].speed
        game['collapse']=True
        try:game['apartment']()
        finally:game['collapse']=False
        game['seal'].enabled = False
        game['bedside_clock'].text = '8:88'
        game['hud'].y=.398
        game['bedside_clock'].color=color.rgb32(255,65,24)
        game['player'].speed = self.saved_speed / 2
        game['dark'] = .55
        game['setphase']('fire_exit')
        if game['lens_active']:
            camera.set_shader_input('desaturate', .18)
        game['announce']('You wake to ringing ears. The apartment is burning. Get outside.', 8)
        game['scene'].set_shader_input('mist_color', (.22, .08, .025, 1))
        game['scene'].set_shader_input('mist_range', (2, 15))
        for audio in game['audio_instances'][:]:
            game['stop_sound'](audio)
        game['sound']('ear_ring')
        self.rng=random.Random(401)
        self.fire=Inferno(game)
        from collapse import Collapse
        self.collapse=Collapse(game)

    def update_fire(self,dt):
        self.collapse.update(dt)
        self.fire.impact=self.collapse.time
        shock=self.collapse.breaker
        if self.fire.update(0 if shock.stunned else dt,self.age) and not shock.stunned:
            self.leave_house()
        else:
            shock.finish_frame()

    def leave_house(self):
        g=self.g
        camera.rotation_z=0
        self.collapse=None
        g['crt_body']=g['cold_door']=None
        self.age=0.0
        g['player'].speed=self.saved_speed
        g['player'].enabled=False
        mouse.locked=False
        g['night']=False
        g['clear']()
        if self.repeat:
            g['aftermath']=None
            g['dark']=0
            g['shade'].color=color.clear
            g['scene'].set_shader_input('burn_age',0.)
            g['announce']('')
            g['morning'].wake(escaped=True)
            return
        g['setphase']('fall_grass')
        g['shade'].color=color.clear
        for effect in (g['vignette'],g['frost'],g['grain'],g['soft_haze']):
            effect.enabled=False
        camera.parent=g['scene']
        camera.position=(0,1.68,-2)
        camera.rotation=(4,0,0)
        g['window'].color=color.rgb32(3,7,14)
        g['scene'].set_shader_input('mist_color',(0,0,0,0))
        g['scene'].fog_density=0
        if g['lens_active']:
            camera.set_shader_input('desaturate',0.)
            camera.set_shader_input('blur_strength',0.)
            camera.set_shader_input('cold',0.)
        self.build_yard()
        from airborne import drift
        drift(g,(0,3.61,0),(10,7.1,9,.036),(1.,.62,.26),1.21,284)
        g['lighting'].exterior(g['world'])
        g['sound']('wind',True)
        g['announce']('Your knees give way. Cold grass. The stars are still here.',7)

    def build_yard(self):
        g=self.g
        world=g['world']
        # Actual terrain, kerb, pavement seams, road and three-dimensional houses.
        Entity(parent=world,model='cube',position=(0,-.15,3),scale=(26,.3,32),
               color=color.rgb32(23,43,33),unlit=True)
        road=Entity(parent=world,model='cube',position=(0,-.12,12),scale=(80,.25,7),
                    color=color.rgb32(58,65,73),unlit=True)
        g['apply_tex'](road, g['P']+'asphalt_033.png')
        road.texture_scale=(24,5)
        road.shader=exterior_shader
        road.set_shader_input('surface_type',1)
        for z in (10.2,13.8):
            Entity(parent=world,model='cube',position=(0,.012,z),scale=(65,.005,.07),
                   color=color.rgb32(128,129,115),unlit=True)
        Entity(parent=world,model='cube',position=(0,-.06,8.4),scale=(65,.16,.22),
               color=color.rgb32(87,93,95),unlit=True)
        Entity(parent=world,model='cube',position=(0,-.08,7.3),scale=(65,.2,1.8),
               color=color.rgb32(56,63,66),unlit=True)
        # Bake the static facade details together. Leave the road shader,
        # grass, stars, lamps and falling camera independent.
        architecture=Entity(parent=world)
        for i in range(-25,26):
            Entity(parent=architecture,model='cube',position=(i*1.2,.026,7.3),scale=(.012,.004,1.7),
                   color=color.rgb32(29,35,40),unlit=True)
        for side in (-1,1):
            for j in range(3):
                x=side*(10+j*6)
                house=Entity(parent=architecture,position=(x,0,21+j*4))
                facade=Entity(parent=house,model='cube',y=3,scale=(5,6,5),
                              color=color.rgb32(102+j*5,109+j*4,120+j*4),unlit=True)
                g['apply_tex'](facade,g['P']+'wall_liminal.png')
                facade.texture_scale=(3,4)
                facade.shader=exterior_shader
                facade.set_shader_input('surface_type',2)
                Entity(parent=house,model='cube',y=6.05,scale=(5.25,.16,5.25),
                       color=color.rgb32(29,36,46),unlit=True)
                Entity(parent=house,model='cube',position=(0,.85,-2.55),scale=(.95,1.7,.08),
                       color=color.rgb32(22,29,35),unlit=True)
                for pipe_x in (-2.35,2.35):
                    Entity(parent=house,model='cube',position=(pipe_x,3,-2.57),scale=(.065,6,.065),
                           color=color.rgb32(48,56,62),unlit=True)
                for floor in (.25,2.4,4.2):
                    Entity(parent=house,model='cube',position=(0,floor,-2.56),scale=(5.1,.09,.12),
                           color=color.rgb32(73,81,91),unlit=True)
                for row in (1.4,3.2,5):
                    for col in (-1.55,0,1.55):
                        Entity(parent=house,model='cube',position=(col,row,-2.53),
                               scale=(1.0,1.20,.055),color=color.rgb32(65,76,89),unlit=True)
                        Entity(parent=house,model='cube',position=(col,row-.57,-2.62),
                               scale=(1.05,.07,.18),color=color.rgb32(91,100,108),unlit=True)
                        Entity(parent=house,model='cube',position=(col,row,-2.59),scale=(.85,1.05,.025),
                               color=color.rgb32(119,109,76) if self.rng.random()<.24 else color.rgb32(11,20,29),
                               unlit=True)
        architecture.clearModelNodes()
        architecture.flattenStrong()
        for x in (-4,4):
            Entity(parent=world,model='cube',position=(x,1.9,7),scale=(.075,3.8,.075),
                   color=color.rgb32(35,42,46),unlit=True)
            Entity(parent=world,model='cube',position=(x,3.8,6.65),scale=(.11,.07,.8),
                   color=color.rgb32(55,59,61),unlit=True)
            Entity(parent=world,model='sphere',position=(x,3.75,6.3),scale=(.25,.06,.2),
                   color=color.rgb32(255,217,149),unlit=True)
        # Thousands of tapered grass blades with fixed three-dimensional roots.
        vertices=[];colors=[]
        for _ in range(11000):
            x=self.rng.uniform(-12,12);z=self.rng.uniform(-7,6.3)
            h=self.rng.uniform(.055,.20);w=self.rng.uniform(.006,.016)
            lean=self.rng.uniform(-.045,.045)
            shade=self.rng.uniform(.60,1.15)
            tint=color.rgb32(int(36*shade),int(66*shade),int(44*shade))
            vertices.extend(((x-w,0,z),(x+w,0,z),(x+lean,h,z+.012)))
            colors.extend((tint,tint,tint))
        Entity(parent=world,model=Mesh(vertices=vertices,colors=colors,mode='triangle'),
               double_sided=True,unlit=True)
        # Irregular tree branches frame the sky. They are geometry rather than a backdrop.
        for side in (-1,1):
            base=Vec3(side*5,0,0)
            trunk=Entity(parent=world,model='cube',position=base+Vec3(0,2.7,0),
                         scale=(.34,5.4,.32),color=color.rgb32(15,23,25),unlit=True)
            for i in range(14):
                a=base+Vec3(0,2.8+i*.13,0)
                b=a+Vec3(side*self.rng.uniform(.8,2.8),self.rng.uniform(.8,2),self.rng.uniform(-2,2))
                limb=Entity(parent=world,model='cube',position=(a+b)/2,
                            scale=(.065,.07,(b-a).length()),color=color.rgb32(12,20,24),unlit=True)
                limb.look_at(b)
                Entity(parent=world,model='sphere',position=b,scale=(1.2,.65,1.1),
                       color=color.rgb32(11,23,24),unlit=True)
        star_vertices=[];star_colors=[]
        for _ in range(900):
            x=self.rng.uniform(-85,85);z=self.rng.uniform(-80,90);y=self.rng.uniform(38,76)
            r=self.rng.uniform(.024,.075)
            star_vertices.extend(((x-r,y,z-r),(x+r,y,z-r),(x+r,y,z+r),
                                  (x-r,y,z-r),(x+r,y,z+r),(x-r,y,z+r)))
            shade=self.rng.randint(120,218)
            star_colors.extend([color.rgb32(shade,shade,min(255,shade+22))]*6)
        Entity(parent=world,model=Mesh(vertices=star_vertices,colors=star_colors,mode='triangle'),
               unlit=True,double_sided=True)
        # Rounded seal profile with no ears, a broad belly and a visible front flipper.
        outline=[(-4.5,-.7),(-4.08,-.1),(-4.5,.4),(-3.8,.15),(-3.1,.27),
                 (-2.7,.9),(-1.65,1.35),(-.4,1.38),(.65,1.19),(1.4,1.25),
                 (1.85,1.85),(2.5,2.13),(3.12,2.00),(3.5,1.63),(3.6,1.24),
                 (4.05,1.04),(4.12,.83),(3.7,.64),(3.15,.4),(2.3,.05),
                 (1.25,-.52),(1.4,-1.25),(.83,-1.48),(.18,-.77),
                 (-1.,-.83),(-2.2,-.61),(-3.2,-.4),(-3.8,-.9),(-4.5,-.7)]
        # Additional stars mark the eye, muzzle, and the ends of three whiskers.
        detail=[(2.97,1.49),(4.05,.94),(4.85,1.28),(4.88,.91),(4.70,.57),(3.62,.94)]
        to_world=lambda x,z:Vec3(x*2.8,38,5-z*2.8)
        self.targets=[to_world(x,z) for x,z in outline+detail]
        self.starts=[Vec3(self.rng.uniform(-32,32),self.rng.uniform(35,48),self.rng.uniform(-27,35))
                     for _ in self.targets]
        self.stars=[Entity(parent=world,model='sphere',position=start,scale=.24,
                           color=color.rgb32(224,237,255),unlit=True) for start in self.starts]
        self.links=[]
        pairs=[(i,i+1) for i in range(len(outline)-1)]
        muzzle=len(outline)+5
        pairs.extend((muzzle,len(outline)+i) for i in (1,2,3,4))
        for first,second in pairs:
            a,b=self.targets[first],self.targets[second]
            e=Entity(parent=world,model='cube',position=(a+b)/2,
                     scale=(.045,.045,(b-a).length()),color=color.rgba32(146,186,226,0),unlit=True)
            e.look_at(b)
            self.links.append(e)

    def update(self, dt):
        self.age+=dt
        if self.g['phase']=='fire_exit':
            self.update_fire(dt)
            return
        if self.g['phase']=='fall_grass':
            t=min(1,self.age/2.3)
            ease=t*t*(3-2*t)
            camera.position=Vec3(0,1.68*(1-ease)+.17*ease,-2+1.35*ease)
            camera.rotation=(lerp(4,-82,ease),0,0)
            if t>=1:
                self.g['setphase']('seal_stars')
                self.age=0
        if self.g['phase']=='seal_stars':
            t=max(0,min(1,(self.age-1)/8))
            ease=t*t*(3-2*t)
            for e,a,b in zip(self.stars,self.starts,self.targets):
                e.position=lerp(a,b,ease)
            for e in self.links:
                e.color=color.rgba32(146,186,226,int(190*max(0,(t-.7)/.3)))
            if self.age>10 and 'constellation' not in self.g['visited']:
                self.g['visited'].add('constellation')
                self.g['announce']('It found its way home. Above the fire, the seal is made of stars.',9)
