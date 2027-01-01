"""The controller owns a single set of Panda collision probes in world space."""
from panda3d.core import CollisionTraverser, CollisionNode, CollisionHandlerQueue, CollisionSegment, CollisionRay
from ursina import scene, mouse, held_keys, time, Vec3, clamp

class WalkProbe:
    def __init__(self):
        self.walker=CollisionTraverser()
        self.gravity=CollisionTraverser()
        self.solids=[]
        # The two forward and two sliding probes share one traversal.
        for i in range(5):
            node=CollisionNode('stic-motion')
            node.setIntoCollideMask(0)
            shape=CollisionSegment() if i<4 else CollisionRay(0,0,0,0,-1,0)
            node.addSolid(shape)
            np=scene.attachNewNode(node)
            queue=CollisionHandlerQueue()
            (self.walker if i<4 else self.gravity).addCollider(np,queue)
            self.solids.append((shape,queue))

    def step(self,p):
        p.rotation_y+=mouse.velocity[0]*p.mouse_sensitivity[1]
        p.camera_pivot.rotation_x=clamp(p.camera_pivot.rotation_x-mouse.velocity[1]*p.mouse_sensitivity[0],-90,90)
        f=held_keys['w']-held_keys['s']
        r=held_keys['d']-held_keys['a']
        p.direction=Vec3(p.forward*f+p.right*r).normalized() if f or r else Vec3(0)
        def hit(i):
            queue=self.solids[i][1]
            if not queue.getNumEntries():return
            queue.sortEntries()
            for contact in queue.getEntries():
                target=contact.getIntoNodePath().getParent()
                if target in scene.collidables and target not in p.ignore_list:return contact
        if f or r:
            delta=p.direction*.5
            for i,(h,d) in enumerate(((.5,delta),(p.height-.1,delta),
                    (1,Vec3(.5 if delta.x>0 else -.5,0,0)),(1,Vec3(0,0,.5 if delta.z>0 else -.5)))):
                a=p.position+Vec3(0,h,0)
                seg=self.solids[i][0]
                seg.setPointA(a);seg.setPointB(a+d)
            self.walker.traverse(p.traverse_target)
            if not hit(0) and not hit(1):
                step=p.direction*(time.dt*p.speed)
                if hit(2):step.x=0
                if hit(3):step.z=0
                p.position+=step
        if not p.gravity:return
        # Ground must be sampled AFTER movement, including at stairs and doors.
        origin=p.position+Vec3(0,p.height,0)
        self.solids[4][0].setOrigin(origin)
        self.gravity.traverse(p.traverse_target)
        floor=hit(4)
        distance=origin.y-floor.getSurfacePoint(scene).y if floor else 9999
        if distance<=p.height+.1:
            if not p.grounded:p.land()
            p.grounded=True
            # World-space normals inherit the collider scale, especially on thin steps.
            if floor.getSurfaceNormal(scene).normalized().y>.7 and p.height-distance<.5:p.y=origin.y-distance
        else:
            p.grounded=False
            p.y-=min(p.air_time,distance-.05)*time.dt*100
            p.air_time+=time.dt*.25*p.gravity
