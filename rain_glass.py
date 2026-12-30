"""Window transmission, moving drops and parallax on the distant skyline."""
from ursina import Shader

rain_glass=Shader(name='window_glass',language=Shader.GLSL,vertex="""#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelMatrix;
in vec4 p3d_Vertex;
in vec2 p3d_MultiTexCoord0;
out vec3 p;
out vec2 st;
void main(){
    p=(p3d_ModelMatrix*p3d_Vertex).xyz;
    st=p3d_MultiTexCoord0;
    gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;
}
""",fragment="""#version 130
uniform sampler2D p3d_Texture0;
uniform mat4 p3d_ViewMatrixInverse;
uniform vec4 environment;
uniform vec4 p3d_ColorScale;
uniform vec4 cut_plane;
uniform float pane;
in vec3 p;
in vec2 st;
out vec4 fragColor;
float hash(vec2 a){vec3 b=fract(a.xyx*vec3(.1031,.103,.0973)); b+=dot(b,b.yzx+33.33);return fract((b.x+b.y)*b.z);}
vec3 drops(vec2 pos,float t){
    float col=floor(pos.x);
    float seed=hash(vec2(col,16.));
    pos.y+=t*(.15+.52*seed)+10.*seed;
    vec2 id=floor(pos);
    vec2 q=fract(pos)-.5;
    q.x+=.57*(hash(id)-.5)+.034*sin(9.*pos.y);
    q.y+=.25*(hash(id+3.)-.5);
    vec2 d=q*vec2(1.,1.68);
    float r=length(d);
    float mask=1.-smoothstep(.08,.136,r);
    float tail=(1.-smoothstep(.002,.036,abs(q.x)))*smoothstep(.06,.15,q.y);
    float glint=1.-smoothstep(.01,.052,length(d-vec2(-.034,.056)));
    return vec3(d*mask,glint+.16*tail+.15*mask);
}
void main(){
    if(dot(cut_plane,vec4(p,1.))<-.001)discard;
    vec3 view=normalize(p3d_ViewMatrixInverse[3].xyz-p);
    float t=environment.x;
    vec3 d=drops(st*vec2(17.,8.),t);
    if(environment.w>1.5)d+=.64*drops(st*vec2(32.,22.)+4.,0.);
    vec2 uv=(st-.5)*.77+.5+vec2(pane*.063,0.)-.12*view.xy+.22*d.xy;
    vec3 town=texture(p3d_Texture0,uv).rgb;
    vec3 haze=vec3(.23,.355,.48)*(.45+.6*st.y);
    vec3 c=mix(town*vec3(.69,.82,1.),haze,.31);
    if(environment.w>1.5){
        vec3 sum=texture(p3d_Texture0,uv+vec2(.015,0.)).rgb+texture(p3d_Texture0,uv-vec2(.015,0.)).rgb;
        c+=max(sum-.81,vec3(0.))*.25;
    }
    vec3 lamp=p.x< -1.5?vec3(-4.5,1.14,3.6):vec3(1.86,2.24,2.76);
    lamp.z=2.*p.z-lamp.z;
    vec3 ray=normalize(lamp-p3d_ViewMatrixInverse[3].xyz);
    float halo=pow(max(0.,dot(ray,-view)),122.);
    vec2 edge=min(st,1.-st);
    float fog=1.-smoothstep(.0,.138,min(edge.x,edge.y));
    c=mix(c,vec3(.32,.44,.52),.38*fog);
    c+=halo*vec3(.75,.44,.16)*(.52+3.*length(d.xy));
    c+=d.z*vec3(.45,.61,.75)+vec3(.084,.151,.18)*pow(1.-abs(view.z),3.);
    fragColor=vec4(c*p3d_ColorScale.rgb*environment.z,1.);
}
""",default_input={'pane':0.})
