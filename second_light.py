"""Optics for Second Morning. All coordinates are world or mesh space."""
from ursina import Shader, Mesh, Vec3, color
from panda3d.core import OmniBoundingVolume
from random import Random
from struct import unpack_from,iter_unpack
from functools import lru_cache

V="""#version 130
uniform mat4 p3d_ModelViewProjectionMatrix,p3d_ModelMatrix;
in vec4 p3d_Vertex;
in vec3 p3d_Normal;
out vec3 p,m,n;
void main(){
    m=p3d_Vertex.xyz;
    p=(p3d_ModelMatrix*p3d_Vertex).xyz;
    n=p3d_Normal;
    gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;
}
"""
F="""#version 130
uniform float moment;
in vec3 p,m,n;
out vec4 col;
float hash(vec2 q){return fract(52.982*fract(dot(q,vec2(.06711056,.00583715))));}
float noise(vec2 q){
 vec2 a=floor(q),b=fract(q); b=b*b*(3.-2.*b);
 return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);
}
float fbm(vec2 q){return .52*noise(q)+.26*noise(q*2.13)+.14*noise(q*4.25)+.08*noise(q*8.6);}
"""
def program(name,source):
    return Shader(name=name,language=Shader.GLSL,vertex=V,fragment=F+source)

# Integrate anisotropic scattering through a low mist layer under the sun.
dawn=program('first_sun',"""
uniform mat4 p3d_ViewMatrixInverse;
void main(){
 vec3 d=normalize(p-p3d_ViewMatrixInverse[3].xyz);
 vec3 sun=normalize(vec3(.204,.128,1.));
 float mu=dot(d,sun),r=length(d-sun);
 float mie=.115/pow(max(.064,1.54-1.46*mu),1.5);
 float rayleigh=.5+.5*mu*mu;
 vec3 c=mix(vec3(1.,.68,.46),vec3(.084,.34,.53),smoothstep(-.07,.46,d.y));
 float haze=0.;
 for(int i=0;i<7;i++){
   vec3 s=d*(float(i)+.5)*.57;
   haze+=exp(-abs(s.y)*4.5)*(.3+.7*noise(s.xz*2.+vec2(moment*.008,s.y*7.)))*.135;
 }
 vec2 uv=d.xy*vec2(8.,26.)+vec2(moment*.018,0.);
 c+=.16*rayleigh*vec3(.33,.58,.94)+vec3(.96,.43,.09)*haze*mie*.38;
 c=mix(c,vec3(1.,.91,.81),smoothstep(.51,.8,fbm(uv))*.38);
 c=mix(c,vec3(1.,.99,.83),1.-smoothstep(.038,.041,r));
 for(int j=0;j<3;j++){
    float i=float(j);
    float ridge=(.032+fbm(vec2(d.x*11.+13.*i,i))* .195)*(.26+abs(d.x*1.5))-.023*i;
    vec3 mountain=mix(vec3(.49,.52,.62),vec3(.053,.153,.226),i*.49);
    if(d.y<ridge)c=mix(mountain,vec3(1.,.74,.56),.4*exp(-4.*r)+haze*.26);
 }
 c+=vec3(.45,.21,.068)*exp(-16.*r);
 col=vec4(c,1.);
}
""")
tide=Shader(name='morning_tide',language=Shader.GLSL,vertex="""#version 130
uniform mat4 p3d_ModelViewProjectionMatrix,capture_mvp,p3d_ModelMatrix;
in vec4 p3d_Vertex;
out vec4 projected;
out vec3 world;
void main(){
 projected=capture_mvp*p3d_Vertex;
 gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;
 world=(p3d_ModelMatrix*p3d_Vertex).xyz;
}""",fragment="""#version 130
in vec4 projected;
in vec3 world;
uniform float moment;
uniform sampler2D reflected,film;
uniform vec3 wake;
out vec4 col;
void main(){
 vec2 uv=projected.xy/projected.w*.5+.5;
 vec2 p=world.xz;
 float t=moment;
 vec2 a=texture(film,p*vec2(.17,.68)+vec2(.024,.07)*t).rg-.5;
 vec2 b=texture(film,p*vec2(.11,.29)-vec2(.014,.055)*t).rg-.5;
 vec2 q=a+b+.19*sin(8.*p.y+vec2(1.,3.)*p.x+t);
 vec3 r=texture(reflected,clamp(uv+q*vec2(.023,.053),.002,.998)).rgb;
 float trail=exp(-abs(uv.x-.661+q.y*.09)*23.);
 float shine=smoothstep(.21,.44,q.x)*trail;
 vec3 c=mix(vec3(.018,.165,.23),r,.51+.28*smoothstep(.5,9.,p.y));
 c+=vec3(1.,.72,.36)*(.18*trail+.82*shine);
 vec2 delta=p-wake.xy;
 float edge=abs(abs(delta.x)+delta.y*.39+.027*q.y);
 float foam=(1.-smoothstep(.012,.095,edge))*smoothstep(-2.,-.2,delta.y)*step(delta.y,0.);
 c+=wake.z*vec3(.45,.78,.88)*foam*(.68+.25*sin(delta.y*27.+t*6.));
 col=vec4(c,1.);
}""")
voidsky=program('green_distance',"""
void main(){
 vec2 q=m.xy*3.;
 float f=fbm(q*5.+vec2(moment*.02,moment*.063));
 float shaft=fbm(q*vec2(44.,3.)+moment*.027);
 vec3 c=mix(vec3(.001,.016,.02),vec3(.029,.36,.218),f*f+.3*shaft);
 c+=vec3(.033,.36,.16)*exp(-length(q)*2.1)*(.38+shaft);
 col=vec4(c,1.);
}
""")
gem=program('garnet',"""
uniform mat4 p3d_ViewMatrixInverse;
void main(){
 vec3 v=normalize(p3d_ViewMatrixInverse[3].xyz-p);
 vec3 normal=normalize(cross(dFdx(p),dFdy(p)));
 vec3 r=reflect(-v,normal);
 float facet=.5+.5*sin(24.*r.y+12.*r.x);
 float highlight=pow(max(0.,dot(r,normalize(vec3(-.41,.54,-.71)))),16.);
 float sheen=pow(1.-abs(dot(normal,v)),3.);
 vec3 ruby=mix(vec3(.21,.002,.027),vec3(.95,.016,.073),facet*.58+.39*abs(r.z));
 ruby+=vec3(1.,.65,.63)*highlight+sheen*vec3(.65,.15,.18);
 col=vec4(ruby,1.);
}
""")
stone=program('obsidian_inlay',"""
uniform mat4 p3d_ViewMatrixInverse;
void main(){
 vec3 v=normalize(p3d_ViewMatrixInverse[3].xyz-p);
 vec3 norm=normalize(cross(dFdx(p),dFdy(p)));
 float edge=1.-abs(dot(norm,v));
 vec3 r=reflect(-v,norm);
 float vein=abs(sin(28.*p.y+18.*p.x+13.*fbm(p.xy*17.+p.z)));
 vec3 c=vec3(.012,.014,.029)+vec3(.23,.32,.41)*pow(max(0.,r.y),4.)+.19*pow(edge,3.);
 c+=vec3(.86,.013,.039)*(1.-smoothstep(.011,.145,vein))*(.7+.27*sin(moment*2.1));
 col=vec4(c,1.);
}
""")
skin=program('hand_in_green',"""
uniform float loss;
float line(vec2 p,vec2 a,vec2 b){
 vec2 v=b-a;
 return length(p-a-v*clamp(dot(p-a,v)/dot(v,v),0.,1.));
}
void main(){
 vec2 xy=m.xy;
 float dust=hash(floor((xy+m.z*.17)*124.));
 float band=loss-(1.36-m.y)*.31-.21*dust;
 if(band>0.)discard;
 vec3 N=normalize(n);
 vec3 L=normalize(vec3(-.65,.75,-.65));
 float nl=dot(N,L);
 float veins=fbm(xy*10.+.12);
 float ridge=sin(410.*length((xy-vec2(.15,-.075))*vec2(1.,.84))+.9*veins);
 vec2 bend=xy+vec2(.0,.032*sin(6.*xy.x+xy.y*19.)+.006*noise(xy*58.));
 float wrinkle=min(line(bend,vec2(-.385,.235),vec2(.156,.169)),
                   line(bend,vec2(-.198,.031),vec2(.297,.133)));
 wrinkle=min(wrinkle,abs(length((xy-vec2(.39,-.173))*vec2(1.,.77))-.327));
 if(m.y>.46)wrinkle=min(wrinkle,abs(sin((m.y-.495+xy.x*.067+.023*sin(31.*xy.x))*11.6))*.105);
 vec3 albedo=mix(vec3(.59,.31,.21),vec3(.88,.545,.406),.28+.55*veins);
 albedo*=1.+.017*ridge+.04*(dust-.5)-.17*(1.-smoothstep(.0,.012,wrinkle));
 float rim=pow(1.-abs(N.z),2.);
 // Approximate subsurface transmission, strongest in the finger pads.
 float thin=smoothstep(.12,.72,m.y)+.33*rim;
 float transmit=exp(-abs(N.z)*2.9)*(.27+.7*thin)*clamp(.7-.55*nl,0.,1.);
 vec3 c=albedo*(.24+.83*max(0.,(nl+.35)/1.35));
 c+=vec3(.81,.142,.061)*transmit;
 c+=vec3(.095,.5,.32)*rim+vec3(.028,.098,.072)*max(0.,N.x);
 c+=vec3(1.,.72,.31)*smoothstep(-.027,0.,band);
 col=vec4(c,1.);
}
""")
grit=Shader(name='sand_escape',language=Shader.GLSL,vertex="""#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform float loss;
in vec4 p3d_Vertex;
out float heat;
void main(){
 vec3 p=p3d_Vertex.xyz;
 float a=fract(sin(dot(p,vec3(33.,7.7,16.2)))*441.47);
 float b=fract(374.21*a);
 float z=loss-(1.36-p.y)*.31-.20*a;
 heat=step(0.,z)*(1.-smoothstep(.08,.64,z))*(.28+.72*b);
 z=max(z,0.);
 p+=z*vec3(.6+2.*a+sin(b*19.+z*12.),b*4.-1.4-z*2.,1.-b*2.);
 gl_Position=p3d_ModelViewProjectionMatrix*vec4(p,1.);
}
""",fragment="""#version 130
in float heat;
out vec4 col;
void main(){if(heat<.06)discard;col=vec4(1.,.74,.41,heat);}
""")
@lru_cache(1)
def hand_data(path):
    data=path.read_bytes()
    count,faces=unpack_from('<II',data)
    def rows(fmt,a,b):return list(iter_unpack(fmt,data[a:b]))
    v=rows('<fff',8,8+12*count)
    n=rows('<fff',8+12*count,8+24*count)
    t=rows('<iii',8+24*count,len(data))
    assert len(t)==faces
    return v,n,t

def build_hand(g,root):
    positions,normals,triangles=hand_data(g['ROOT']/'assets'/'palm.bin')
    make=g['Prop']
    wrist=make(parent=root)
    wrist.set_shader_input('loss',-1.)
    make(parent=wrist,model=Mesh(vertices=positions,triangles=triangles,normals=normals),
         shader=skin,double_sided=True)
    grains=make(parent=wrist,model=Mesh(vertices=positions[::(5 if g['lighting'].level>1 else 12)],
                mode='point',thickness=2,render_points_in_3d=False),shader=grit)
    grains.set_depth_write(False)
    grains.node().setBounds(OmniBoundingVolume());grains.node().setFinal(True)
    return wrist

