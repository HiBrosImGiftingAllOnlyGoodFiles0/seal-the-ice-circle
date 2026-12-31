"""Quarter-size separable highlight bloom and depth-based ambient occlusion."""
from panda3d.core import Texture,Shader as Program,Vec2

def install_glow(camera):
    vertex="""#version 130
    uniform mat4 p3d_ModelViewProjectionMatrix;
    in vec4 p3d_Vertex;in vec2 p3d_MultiTexCoord0;
    out vec2 uv;
    void main(){gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;uv=p3d_MultiTexCoord0;}
    """
    fragment="""#version 130
    in vec2 uv;uniform sampler2D image;uniform vec2 axis;
    out vec4 c;
    void main(){
        vec2 px=axis/vec2(textureSize(image,0));
        vec3 acc=vec3(0.);
        for(int i=-5;i<=5;i++){
           float k=float(i);
           vec3 s=texture(image,uv+px*k).rgb;
           if(axis.x>0.)s*=smoothstep(.68,.99,dot(s,vec3(.31,.6,.09)));
           acc+=s*exp(-k*k*.088);
        }
        c=vec4(acc*.17,1.);
    }
    """
    src=camera.render_texture
    program=Program.make(Program.SL_GLSL,vertex,fragment)
    for name,axis in [('bloom-x',Vec2(4.,0)),('bloom-y',Vec2(0,1.))]:
        dest=Texture(name)
        dest.setWrapU(Texture.WM_clamp);dest.setWrapV(Texture.WM_clamp)
        q=camera.filter_manager.renderQuadInto(name,div=4,colortex=dest)
        q.setShader(program);q.setShaderInput('image',src);q.setShaderInput('axis',axis)
        src=dest
    camera.set_shader_input('bloom',src)

from ursina import Shader
def make_lens():
    return Shader(name='liminal_lens_035',language=Shader.GLSL,vertex='''
#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
in vec4 p3d_Vertex;
in vec2 p3d_MultiTexCoord0;
out vec2 uv;
void main(){ gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex; uv=p3d_MultiTexCoord0; }
''',fragment='''
#version 130
uniform sampler2D tex;
uniform sampler2D dtex;
uniform sampler2D bloom;
uniform float grade;
uniform float ray_scale;
float distanceAt(vec2 q){
    float z=texture(dtex,q).r;
    return .047/(1.-z*(1.-.047/150.));
}
float ao(vec2 p){
    float z=distanceAt(p);
    if(z>14. || z<.08)return 1.;
    vec2 size=vec2(textureSize(dtex,0));
    vec2 r=clamp(size.y*.024/z,2.,15.)/size;
    float occ=0.;
    for(int i=0;i<5;i++){
        float a=float(i)*2.4;
        vec2 d=vec2(sin(a),cos(a))*r*(.4+.15*float(i));
        vec2 delta=z-vec2(distanceAt(p+d),distanceAt(p-d));
        vec2 weight=1.-smoothstep(.14,.57,abs(delta));
        occ+=smoothstep(.011,.118,dot(delta,weight))*.2;
    }
    return 1.-.34*occ;
}
uniform float blur_strength;
uniform float desaturate;
uniform float cold;
uniform float lid;
uniform vec3 palette;
in vec2 uv;
out vec4 color;
void main(){
    vec3 rgb=texture(tex,uv).rgb;
    vec2 p=uv-0.5;
    float edge=smoothstep(0.12,0.65,length(p*vec2(1.15,1.0)));
    vec2 d=p*(0.001+0.013*edge)*blur_strength;
    if(blur_strength>0.01){
        vec3 soft=(rgb*4.0+texture(tex,clamp(uv+d,0.0,1.0)).rgb+
            texture(tex,clamp(uv-d,0.0,1.0)).rgb+
            texture(tex,clamp(uv+d.yx,0.0,1.0)).rgb+
            texture(tex,clamp(uv-d.yx,0.0,1.0)).rgb)/8.0;
        rgb=mix(rgb,soft,edge*0.80+0.10);
    }
    if(ray_scale>0.){
        vec2 dim=vec2(textureSize(dtex,0));
        vec2 lens=ray_scale*vec2(1.,dim.y/dim.x);
        vec3 pos=vec3(p*2.*lens,1.)*distanceAt(uv);
        vec3 normal=normalize(cross(dFdx(pos),dFdy(pos)));
        vec3 dir=reflect(normalize(pos),normal);
        if(pos.z<19. && pos.z>.22 && abs(normal.y)>.55 && dir.z>0.){
            float prev=-1.;
            for(int i=1;i<=36;++i){
                float f=float(i);
                vec3 q=pos+dir*(.06*f+.012*f*f);
                vec2 sampleUV=.5+q.xy/(2.*lens*q.z);
                if(any(lessThan(sampleUV,vec2(0.)))||any(greaterThan(sampleUV,vec2(1.))))break;
                float dz=q.z-distanceAt(sampleUV);
                if(prev<-.008 && dz>=0. && dz<.065+.008*f && i>1){
                    vec2 edge=min(sampleUV,1.-sampleUV);
                    float fresnel=pow(1.-abs(dot(normal,normalize(pos))),3.);
                    rgb=mix(rgb,texture(tex,sampleUV).rgb,(.215+.38*fresnel)*(1.-smoothstep(8.,19.,pos.z))*(1.-smoothstep(15.,36.,f))*smoothstep(0.,.075,min(edge.x,edge.y)));
                    break;
                }
                prev=dz;
            }
        }
    }
    if(grade>1.5)rgb*=ao(uv);
    if(grade>.5)rgb+=texture(bloom,uv).rgb*.19*(1.-rgb*.79);
    float gray=dot(rgb,vec3(0.299,0.587,0.114));
    rgb=mix(rgb,vec3(gray),desaturate*.76);
    rgb=mix(rgb,rgb*vec3(.91,.95,1.035),cold);
    rgb=pow(max(rgb,vec3(.0001)),vec3(1.07))*mix(vec3(1.),palette,.8);
    float openEye=1.-smoothstep(.0,.088,abs(p.y)+p.x*p.x*.41-.69+.80*lid);
    color=vec4(rgb*openEye,1.0);
}
''',default_input={'grade':3.,'blur_strength':0.6,'desaturate':1.0,'cold':0.0,
                   'lid':0.,'palette':(1.,1.,1.),'ray_scale':0.})
