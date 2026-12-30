"""Atmospheric layers used by Visual Patch. Coordinates use the original apartment scale."""
from ursina import Entity, Shader, Vec3, Vec4, color, scene
import math, random, os
from functools import partial
Entity=partial(Entity,add_to_scene_entities=False)

_PLANE = '''#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
in vec4 p3d_Vertex;
in vec2 p3d_MultiTexCoord0;
out vec2 uv;
void main(){uv=p3d_MultiTexCoord0;gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;}
'''
_FOG = '''#version 130
uniform vec4 p3d_ColorScale;
uniform vec4 environment;
uniform float style;
in vec2 uv;
out vec4 fragColor;
float hash(vec2 a){return fract(sin(dot(a,vec2(38.4,75.7)))*13321.21);}
float noise(vec2 p){
 vec2 f=fract(p);f=f*f*(3.-2.*f);p=floor(p);
 return mix(mix(hash(p),hash(p+vec2(1,0)),f.x),mix(hash(p+vec2(0,1)),hash(p+1.),f.x),f.y);
}
void main(){
 vec2 p=(uv-.5)*2.;
 float t=environment.x;
 float a=1.-smoothstep(.06,.99,length(p));
 vec3 c=p3d_ColorScale.rgb;
 if(style>2.5){
    vec2 q=vec2(uv.x+sin(t*.73+uv.y)*.01,uv.y);
    float glow=.22+.45*q.y+.25*noise(q*vec2(8.,5.)+vec2(t*.16,0.));
    float streak=step(.968,hash(vec2(floor(q.x*84.),0.)))*smoothstep(.8,1.,fract(q.y*.85+t*.45));
    c*=glow+streak*.48;
    a=1.;
 }else if(style>1.5){
    a=(1.-smoothstep(.19,.99,abs(p.x)))*smoothstep(0.,.97,uv.y);
    a*=.65+.26*sin(p.x*17.)+.08*sin(p.x*41.);
 }else if(style>.5){
    vec2 q=uv*4.5+vec2(sin(t*.42+p.y)*.32,-t*.33);
    float n=noise(q)*.68+noise(q*2.1+.2*t)*.32;
    a*=smoothstep(.08,.84,n); c*=.74+.45*n;
 }else a=pow(a,2.5);
 fragColor=vec4(c,a*p3d_ColorScale.a);
}
'''
mist_shader=Shader(name='polar_veil',language=Shader.GLSL,vertex=_PLANE,fragment=_FOG,default_input={'style':0.})

def veil(parent,pos,size,tint,style=0,face=True,rotation=(0,0,0)):
    e=Entity(parent=parent,model='quad',shader=mist_shader,position=pos,scale=size,rotation=rotation,
             color=color.rgba32(*tint),billboard=face,double_sided=True)
    e.set_shader_input('style',float(style))
    e.set_depth_write(False)
    return e

def quality(settings,app):
    choice=settings['quality']
    if choice!='auto': return ('low','medium','high').index(choice)+1
    name=app.win.getGsg().getDriverRenderer().lower()
    if any(s in name for s in ('intel','basic render','llvmpipe')):return 1
    return 3 if (os.cpu_count() or 2)>=8 else 2

class Lighting:
    def __init__(self,g):
        self.g=g
        self.time=0.
        self.pool=[]
        self.level=quality(g['settings'],g['app'])
        self.update(0)
    def update(self,dt):
        self.time+=dt
        g=self.g
        phase=g['phase']
        cfg=g['settings']
        if g.get('lens_active'):
            import math
            active=cfg.get('ssr',False) and phase in ('ice_drop','follow','quest_route','circle','quest_circle')
            cam=g['camera']
            cam.set_shader_input('ray_scale',float(math.tan(math.radians(cam.fov*.5))) if active else 0.)
            g['camera'].set_shader_input('grade',float(self.level if cfg['effects'] else 0))
        mode=-4 if phase in ('darkroom','call_home') else -3 if phase in ('dispatch','shift_end') else -2 if phase=='ride' else -1 if phase=='landing' else 2 if phase=='fire_exit' else 1 if g['night'] else 0
        scene.set_shader_input('environment',Vec4(self.time if cfg['effects'] else 0.,mode,cfg['brightness']/100,self.level))
        seal=g.get('seal')
        if seal and not g['carrying'] and phase!='fire_exit' and not seal.is_empty() and seal.enabled:
            p=seal.world_position
            shade=Vec4(p.x,p.z,0.,.9 if p.y<.12 else .0)
        else: shade=Vec4(0,0,0,0)
        scene.set_shader_input('moving_shadow',shade)
        for i,d in enumerate(self.pool):
            d.enabled=cfg['effects'] and phase=='fill' and i<self.level*5
            if d.enabled:
                t=(self.time*2.6+i*.083)%1
                d.position=(8.30+math.cos(i*1.7)*t*.22,g['water_obj'].y+.015+.16*t*(1-t)*4,
                            -3.29+math.sin(i*1.7)*t*.15)
    def windows(self,parent):
        for pos,size,tint in [((-7.48,1.04,5.86),1.26,(255,185,107,108)),((3.1,2.19,4.6),1.23,(255,203,145,103)),((-1.03,1.12,6.95),1.33,(111,184,249,76))]:
            veil(parent,pos,size,tint)
        for pos,sz in [((-7.48,1.,5.94),(.26,.17,.24)),((3.1,2.24,4.6),(.15,.09,.15))]:
            Entity(parent=parent,model='sphere',position=pos,scale=sz,color=color.rgb32(255,210,160),unlit=True)
        self.pool=[Entity(parent=parent,model='quad',scale=.016,billboard=True,enabled=False,
                          color=color.rgb32(174,226,244),unlit=True) for _ in range(15)]

    def ice(self,parent):
        self.pool=[]
        for x,y,z in [(-9,8,29),(16,6,38),(-23,5,33)]:
            veil(parent,(x,y,z),24,(85,189,215,112))
        for x in [-1.4,-.98,-.56]:
            veil(parent,(x,1.11,14.95),1.35,(159,255,239,155))
        if self.level>1:
            for i in range(6):
                veil(parent,((i%2*2-1)*8,.48,3+4*i),(14,2),(164,195,220,61),1)
    def exterior(self,parent):
        for x in (-4,4):
            veil(parent,(x,3.74,6.25),3.2,(255,184,103,144))
            veil(parent,(x,1.9,6.24),(4,4.1),(255,203,128,58),2)
        for x in (-12,0,12):
            veil(parent,(x,7,42),(42,32),(52,92,144,153))

