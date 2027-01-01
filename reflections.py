"""Three projective reflections. Draw the world through a reflected camera.
The primary view and the reflected lens share the same projection matrix.
"""
from panda3d.core import (Plane,Point3,Vec3,Vec4,BitMask32,Texture,NodePath,
                          CullFaceAttrib,Mat4)
from panda3d.core import Point4
from ursina import Shader,scene,camera,color

REFLECTIONS=BitMask32.bit(11)
INSIDE=BitMask32.bit(12)
VERTEX="""#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 capture_mvp;
in vec4 p3d_Vertex;
out vec4 projected;
out vec2 local;
void main(){
 local=p3d_Vertex.xy;
 projected=capture_mvp*p3d_Vertex;
 gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;
}
"""
glass=Shader(name='silvered_glass',language=Shader.GLSL,vertex=VERTEX,fragment="""#version 130
uniform sampler2D reflected;
uniform sampler2D film;
uniform float wet;
in vec4 projected;
in vec2 local;
out vec4 fragColor;
void main(){
 vec2 uv=projected.xy/projected.w*.5+.5;
 float n=texture(film,local*.74).r;
 float edge=smoothstep(.32,.51,max(abs(local.x),abs(local.y)));
 float haze=.035+.16*edge*(.2+n)+wet*.17*n;
 vec3 rgb=texture(reflected,uv+vec2(n-.5,0.)*.001).rgb;
 rgb=mix(rgb*vec3(.94,.986,1.),vec3(.56,.76,.81),haze);
 fragColor=vec4(rgb,1.);
}
""",default_input={'wet':0.})
floor_gloss=Shader(name='tile_glaze',language=Shader.GLSL,vertex=VERTEX,fragment="""#version 130
uniform sampler2D reflected;
uniform sampler2D film;
in vec4 projected;
in vec2 local;
out vec4 fragColor;
void main(){
 vec2 uv=projected.xy/projected.w*.5+.5;
 float n=texture(film,local*.77).r;
 float puddle=.07+.24*smoothstep(.37,.72,n);
 vec2 p=uv+vec2(n-.52,n-.46)*.013;
 vec3 c=texture(reflected,p).rgb;
 fragColor=vec4(c*vec3(.75,.91,1.),puddle);
}
""")

class Pass:
    def __init__(self,g,label,width):
        app=g['app']
        self.image=Texture(label)
        self.image.setWrapU(Texture.WM_clamp);self.image.setWrapV(Texture.WM_clamp)
        self.image.setMinfilter(Texture.FT_linear)
        self.target=app.win.makeTextureBuffer(label,width,width*9//16,self.image)
        if not self.target:raise RuntimeError('Could not allocate '+label)
        self.target.setSort(-500)
        self.target.setClearColor((.08,.17,.21,1))
        self.cam=app.makeCamera(self.target,scene=app.render,lens=app.cam.node().getLens(),
                                mask=REFLECTIONS,camName=label)
        self.target.setActive(False)
        self.last=None
        self.projection=None
        self.count=0
    def capture(self,app,normal,point):
        plane=Plane(normal,point)
        transform=app.cam.getMat(app.render)*plane.getReflectionMat()
        self.cam.setMat(app.render,transform)
        # Geometry behind the plane, e.g. the wall behind the mirror, must be cut.
        if self.last!=point:
            holder=NodePath('reflection state')
            holder.setAttrib(CullFaceAttrib.makeReverse(),100)
            holder.setShaderInput('cut_plane',Vec4(normal,-normal.dot(point)),100)
            self.cam.node().setInitialState(holder.getState())
            self.last=point
        self.target.setActive(True)
    def close(self,app):
        if self.cam in app.camList:app.camList.remove(self.cam)
        self.cam.removeNode()
        app.graphicsEngine.removeWindow(self.target)

class Bathroom:
    def __init__(self,g):
        self.g=g
        self.passes=[]
        self.surfaces=[]
        self.primary=g['app'].cam.node()
        self.normal_mask=self.primary.getCameraMask()
        self.level=0
        self.frame=0
        scene.set_shader_input('cut_plane',Vec4(0,0,0,1))
        g['player'].hide(REFLECTIONS)
        camera.ui.hide(REFLECTIONS)
        if not g['SMOKE']:g['app'].taskMgr.add(self.tick,'seal-planar',sort=45)
    def detach(self):
        self.primary.setCameraMask(self.normal_mask)
        self.surfaces=[]
        for r in self.passes:r.target.setActive(False)
    def allocate(self):
        g=self.g
        level=g['lighting'].level
        if self.level!=level:
            for r in self.passes:r.close(g['app'])
            sizes=((320,256,192),(640,448,256),(min(896,max(512,g["app"].win.getXSize()//2)),512,320))[level-1]
            self.passes=[Pass(g,label,w) for label,w in zip(('mirror','bath','tiles'),sizes)]
            self.level=level
        for e,r in zip(self.surfaces,self.passes):
            e.hide(REFLECTIONS)
            e.set_shader_input('reflected',r.image)
            e.set_shader_input('capture_mvp',Mat4.identMat())
            r.projection=None
    def attach(self):
        g=self.g
        p=g['Prop']
        def box(pos,size,tint):
            o=p(parent=g['world'],position=pos,scale=size,model='cube',color=color.rgb32(*tint),shader=g['world_shader'])
            g['surface'](o,'steel')
        box((8.25,1.703,-2.146),(1.28,1.04,.065),(128,144,146))
        mirror=p(parent=g['world'],model='quad',position=(8.25,1.703,-2.19),
                 scale=(1.17,.953),double_sided=True,shader=glass)
        box((8.25,1.166,-2.238),(1.31,.044,.239),(196,202,202))
        p(parent=g['world'],model='cube',position=(8.25,2.278,-2.21),scale=(1.08,.046,.071),
          unlit=True,color=color.rgb32(222,250,255))
        tile=p(parent=g['world'],model='quad',position=(9,.004,-4),rotation_x=90,
               scale=(3.77,3.77),double_sided=True,shader=floor_gloss)
        tile.set_depth_write(False)
        self.surfaces=[mirror,g['water_obj'],tile]
        # Conservative clip-space bounds. Never sample a mirror recursively.
        self.extents=[]
        for obj in self.surfaces:
            lo,hi=obj.model.getTightBounds(obj.model)
            self.extents.append(tuple(Point4(x,y,z,1) for x in (lo.x,hi.x) for y in (lo.y,hi.y) for z in (lo.z,hi.z)))
        for e in (mirror,tile):e.set_shader_input('film',g['texload']('assets/surfaces/noise_256.jpg'))
        # The only opening looks into the entrance hall. Exclude rooms
        # beyond its solid back wall from all additional camera passes.
        for obj in g['world'].getChildren():
            if obj==g['seal']:continue
            b=obj.getBounds()
            if b.isEmpty() or b.isInfinite():continue
            if b.getCenter().x+b.getRadius()<2.8 or b.getCenter().z-b.getRadius()>0.4:
                obj.hide(REFLECTIONS)
            # When the door is fully outside the camera frustum, no ray can
            # reach props wholly outside the room. Leave collision masks intact.
            c=b.getCenter();r=b.getRadius()
            if c.x+r<6.8 or c.z-r> -1.8 or c.z+r< -6.2:obj.hide(INSIDE)
        self.doorway=[Point4(7,y,z,1) for y in (-.1,2.38) for z in (-5.16,-2.84)]
        self.allocate()
    def tick(self,task=None):
        if self.surfaces:
            self.update()
        if task is not None:return task.cont
    def update(self):
        g=self.g
        if self.level!=g['lighting'].level:self.allocate()
        app=g['app']
        pos=app.cam.getPos(app.render)
        forward=app.cam.getQuat(app.render).getForward()
        here=(pos.x>2.4 and -4.3<pos.z<-.55 and g['night'] and not g['menu'].enabled
              and not g['options'].enabled and not g['pause_panel'].enabled)
        inside=False
        if here and pos.x>4.32 and -3.55<pos.z< -1.26 and not g['ruined'] and not g['aftermath']:
            mat=g['world'].getMat(app.cam)*app.cam.node().getLens().getProjectionMat()
            portal=[mat.xform(q) for q in self.doorway]
            inside=all(q.w<=0 for q in portal) or any(all(q[a]*d>1.03*q.w for q in portal)
                                                       for a in (0,1) for d in (-1,1))
        mask=INSIDE if inside else self.normal_mask
        if self.primary.getCameraMask()!=mask:self.primary.setCameraMask(mask)
        self.frame+=1
        if here:
            self.surfaces[0].set_shader_input('wet',g['water']/100.)
            if g['carrying'] and g['seal']:g['seal'].hide(REFLECTIONS)
            elif g['seal']:g['seal'].show(REFLECTIONS)
        for i,(r,e) in enumerate(zip(self.passes,self.surfaces)):
            active=here and e.enabled
            point=e.getPos(app.render) if active else None
            if active:
                facing=(point-pos).dot(forward)
                active=facing>-(.47,.78,1.65)[i]
                if i==0:active=active and pos.z<point.z-.012
            if not active:
                r.target.setActive(False)
                r.projection=None
                continue
            # Keep the projection paired with the captured texture between
            # updates. Prioritise the mirror and stagger water and wet tiles.
            mvp=e.model.getMat(app.cam)*app.cam.node().getLens().getProjectionMat()
            corners=[mvp.xform(q) for q in self.extents[i]]
            if all(q.w<=0 for q in corners) or any(all(q[axis]*sign>q.w*1.015 for q in corners)
                                                   for axis in (0,1) for sign in (-1,1)):
                r.target.setActive(False)
                r.projection=None
                continue
            fresh=r.projection is None
            moving=fresh or not r.projection.almostEqual(mvp,.0002)
            # Projective UVs stay valid when the viewer only rotates. Refresh
            # dynamic objects at the idle cadence while the old view covers it.
            if not fresh and moving and (pos-r.eye).lengthSquared()<.000004:
                old=[r.projection.xform(q) for q in self.extents[i]]
                if all(q.w>0 and max(abs(q.x),abs(q.y))<q.w*.985 for q in old):
                    moving=False
            cadence=((2,4,6),(2,3,4),(2,3,4))[self.level-1][i] if moving else (5,7,12)[i]
            if fresh or (self.frame+i)%cadence==0:
                r.capture(app,Vec3(0,0,-1) if i==0 else Vec3(0,1,0),point)
                e.set_shader_input('capture_mvp',mvp)
                r.eye=pos
                r.projection=mvp
                r.count+=1
            else:r.target.setActive(False)

