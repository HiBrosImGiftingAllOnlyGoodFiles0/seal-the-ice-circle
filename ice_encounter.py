from math import atan2, degrees, hypot, sin
from leads import half

from ursina import Entity, Mesh, color


GLITCH_START = .48
GLITCH_DURATION = .2
TURN_PAUSE = .85
CRACK_TRIGGER_Z = 4.5


class IceEncounter:
    def __init__(self, world):
        self.age = None
        self.crack = Entity(parent=world, enabled=False)
        outline = (
            (-4.6, 7.95, .02), (-3.45, 8.19, .12), (-2.42, 7.91, .10),
            (-1.28, 8.27, .16), (-.38, 7.98, .10), (.34, 8.35, .09),
            (.96, 8.21, .01),
        )
        self.add_crack(outline)
        self.add_crack(((-2.42, 7.92, .07), (-2.02, 7.50, .06), (-1.95, 7.05, .008)))
        self.add_crack(((-.38, 7.99, .06), (-.61, 8.58, .05), (-.25, 8.98, .008)))

        self.glitch = Entity(parent=world, position=(0, 4.5, 26), enabled=False)
        strips = (
            ((-.4, .44, 0), (15.5, .22, 1), (68, 78, 89)),
            ((1.8, .04, -.02), (18, .33, 1), (26, 31, 40)),
            ((-2.6, -.29, -.02), (10, .12, 1), (81, 99, 111)),
            ((4.9, -.49, -.01), (6.5, .16, 1), (78, 69, 88)),
            ((-3.5, .69, 0), (8.1, .07, 1), (91, 106, 116)),
        )
        for position, scale, tint in strips:
            Entity(parent=self.glitch, model='quad', position=position,
                   scale=scale, color=color.rgb32(*tint), double_sided=True, unlit=True)

    def add_crack(self, points):
        # Narrow dark splits lie just above the textured ice.
        vertices = []
        for x, z, width in points:
            vertices.extend(((x, .017, z - 2 - width / 2), (x, .017, z - 2 + width / 2)))
        triangles = []
        for i in range(0, len(vertices) - 2, 2):
            triangles.extend(((i, i + 2, i + 1), (i + 1, i + 2, i + 3)))
        Entity(parent=self.crack, model=Mesh(vertices=vertices, triangles=triangles),
               color=color.rgb32(21, 31, 41), double_sided=True, unlit=True)

    @property
    def seal_paused(self):
        return self.age is not None and self.age < TURN_PAUSE

    def advance(self, dt, seal, player, speed, facing_offset, effects):
        triggered = False
        if self.age is not None:
            self.age += dt
        elif seal.z >= CRACK_TRIGGER_Z and seal.z-player.z<6.8:
            self.age = 0.0
            self.crack.enabled = True
            triggered = True

        self.glitch.enabled = bool(
            effects and self.age is not None
            and GLITCH_START <= self.age < GLITCH_START + GLITCH_DURATION
        )
        if self.seal_paused:
            dx, dz = player.x - seal.x, player.z - seal.z
        elif seal.z-player.z<6.8:
            next_z = min(34.2, seal.z + speed * dt)
            # The seal goes around the right tip and rejoins the original path.
            detour = max(0, min(1, (next_z - CRACK_TRIGGER_Z) / 2.6, (12.5 - next_z) / 2.8))
            next_x = (half(next_z,1)+.95+.24*sin(next_z*.8))*min(1.,max(0.,(34.2-next_z)/3.48))
            dx, dz = next_x - seal.x, next_z - seal.z
            seal.x, seal.z = next_x, next_z
        else:
            return triggered

        if abs(dx) + abs(dz) > 1e-5:
            direction = degrees(atan2(dx, dz)) + (180 if facing_offset else -115)
            turn = (direction - seal.rotation_y + 180) % 360 - 180
            seal.rotation_y += turn * min(1, dt * 10)
        return triggered
