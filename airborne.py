"""One instanced draw per scene. No particle nodes or per-particle frame updates."""
from ursina import Shader,Vec4,Vec3
from panda3d.core import OmniBoundingVolume

shader=Shader(language=Shader.GLSL,vertex="""#version 140
uniform mat4 p3d_ModelViewMatrix,p3d_ProjectionMatrix;
uniform vec4 volume,originSpeed,environment;
in vec2 p3d_MultiTexCoord0;
out vec2 uv;
out float fade;
void main(){
 float id=float(gl_InstanceID)+1.;
 vec4 seed=fract(sin(id*vec4(32.8,33.2,73.4,12.8))*4317.124);
 float t=environment.x*originSpeed.w;
 float life=fract(seed.y+t*(.08+.13*seed.w));
 vec3 p=originSpeed.xyz+volume.xyz*(vec3(seed.x,life,seed.z)-.5);
 p.xz+=volume.xz*vec2(sin(t*.6+seed.w*31.),cos(t*.32+seed.x*21.))*.065;
 vec4 v=p3d_ModelViewMatrix*vec4(p,1.);
 uv=p3d_MultiTexCoord0-.5;
 v.xy+=uv*volume.w*(.38+seed.w);
 fade=sin(life*3.14159)*smoothstep(.12,.7,-v.z)*(.46+.29*sin(seed.x*41.+t*2.));
 gl_Position=p3d_ProjectionMatrix*v;
}
""",fragment="""#version 140
uniform vec3 hue;
in vec2 uv;
in float fade;
out vec4 fragColor;
void main(){
 float d=length(uv);
 fragColor=vec4(hue,fade*(1.-smoothstep(.03,.5,d)));
}
""")
def drift(g,center,size,tint,speed,count):
    e=g['Prop'](parent=g['world'],model='quad',double_sided=True,shader=shader)
    e.setInstanceCount(count*(g['lighting'].level+1)//3)
    e.set_shader_input('originSpeed',Vec4(*center,speed))
    e.set_shader_input('volume',Vec4(*size))
    e.set_shader_input('hue',Vec3(*tint))
    e.set_depth_write(False)
    e.node().set_bounds(OmniBoundingVolume());e.node().set_final(True)
    e.enabled=g['settings']['effects']
    g['airborne']=e
