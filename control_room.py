"""The exchange. Static equipment is batched, with a single responsive CRT surface."""
from math import sin
from ursina import Shader, color
from ursina.shaders import unlit_shader
from keepsakes import clock
from landing import sign
from polar_light import veil

SCOPE = Shader(name='relay_scope', language=Shader.GLSL,vertex="""#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
in vec4 p3d_Vertex;
in vec2 p3d_MultiTexCoord0;
out vec2 st;
void main(){
    st=p3d_MultiTexCoord0;
    gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;
}
""",fragment="""#version 130
uniform vec4 environment;
uniform float tuning;
in vec2 st;
out vec4 fragColor;
void main(){
    vec2 p=st*2.-1.;
    p*=1.+.068*dot(p,p);
    float t=environment.x;
    float x=p.x+t*.61;
    float env=pow(.5+.5*cos(x*10.),6.);
    float wave=sin(x*69.)*.76+sin(x*93.)*.21;
    float d=abs(p.y-wave*(.037+env*(.22+tuning*.21)));
    vec2 cell=abs(fract(p*vec2(8.,4.5))-.5);
    float grid=smoothstep(.44,.5,max(cell.x,cell.y));
    float pulse=exp(-mod(t*.9-p.x,2.)*2.);
    vec3 hue=mix(vec3(.27,1.,.81),vec3(1.,.52,.13),step(1.5,tuning));
    vec3 c=vec3(.015,.08,.094)+hue*(grid*.055+.092*pulse+.71*exp(-d*64.)+.19*exp(-d*9.));
    c*=.9+.1*cos(st.y*480.);
    c*=1.-smoothstep(.91,1.,max(abs(p.x),abs(p.y)));
    fragColor=vec4(c,1.);
}
""")


def equipment(shift, group, solid):
    g=shift.g
    prop=g['Prop'];w=g['world'];b=group.box
    iron=(97,118,118);shell=(160,169,156)
    dark=(36,43,45);paper=(217,203,170);copper=(201,112,48)
    for side in (-1,1):
        x=side*2.39
        # Tall relay racks with service cards and two bundles of patch cables.
        solid((x,1.285,3.35),(1.52,2.57,.79),iron,'steel')
        b((x,1.28,2.936),(1.42,2.47,.052),dark)
        for j in range(6):
            y=.309+j*.383
            b((x,y,2.894),(1.32,.346,.065),shell if j%3 else iron,'steel')
            b((x-.398,y,2.851),(.31,.159,.025),dark)
            b((x-.398,y,2.831),(.257,.12,.026),paper)
            b((x-.398,y,2.815),(.15,.012,.012),dark,angle=16-j*5)
            for i in range(7):
                b((x-.147+.102*i,y+.041,2.847),(.051,.117,.051),dark)
                b((x-.147+.102*i,y+.032+.032*sin(i+j),2.812),(.041,.039,.033),copper if i==j else paper)
        for i in range(4):
            sx=x+.052+.115*i
            group.cable([(sx,1.76,2.83),(sx,1.7,2.64),(sx-.036,.86,2.55),
                         (sx-.167,.67+i*.075,2.59),(sx-.326,.65+i*.075,2.66),
                         (sx-.36,.99,2.79),(sx-.36,1.021,2.849)],.018,copper if i==1 else dark)
        # Cable trays, skirting and light fittings.
        for j in range(3):
            a=side*(2.77+j*.112)
            group.cable([(a,2.54,3.5),(a,2.79,3.33),(a,2.81,-3.84)],.029,iron)
        for i in range(5):
            b((2.87*side,2.746,-3.38+i*1.42),(.58,.051,.079),dark)
        b((3.33*side,.119,0),(.067,.238,7.78),dark)
        b((3.33*side,1.37,0),(.066,.082,7.78),iron,'steel')
        for j in range(6):
            b((side*3.34,.72,-3.2+j*1.28),(.04,1.16,1.254),(49,101,96))
        # Distant amber wall lamps on each side of the clock.
        b((side*1.08,2.35,3.747),(.19,.51,.19),dark)
        prop(parent=w,model='cube',position=(side*1.08,2.35,3.626),scale=(.112,.38,.06),
             shader=unlit_shader,color=color.rgb32(255,177,75))
        veil(w,(side*1.08,2.35,3.547),.94,(255,104,28,128))

    b((0,1.28,3.681),(2.89,2.56,.29),(55,66,64),'steel')
    for i in range(18):
        b((-1.34+i*.158,1.37,3.51),(.077,2.34,.057),dark)
    b((0,1.42,3.427),(2.06,1.24,.15),shell,'steel')
    b((0,1.42,3.32),(1.91,1.095,.1),dark)
    shift.scope=prop(parent=w,model='quad',position=(0,1.42,3.251),scale=(1.83,1.024),
                     shader=SCOPE,double_sided=True)
    shift.scope.set_shader_input('tuning',0.)
    clock(group,-.04,2.49,3.29,.355)
    sign(w,'02   /   17',0,.62,3.355,3.2,(144,186,165))
    # Desk blotter, stitched log book and the signature on tomorrow's page.
    b((.648,.83,1.6),(.91,.018,.608),(44,86,77),'cloth')
    b((.614,.848,1.63),(.598,.017,.407),(106,51,37))
    for side in (-1,1):
        b((.614+.14*side,.873,1.63),(.274,.042,.367),paper)
        for i in range(8):
            b((.614+.14*side,.897,1.51+i*.031),(.221,.003,.005),(108,128,134))
    for j in range(11):
        b((.739+.009*j,.901,1.544+.013*sin(j*2)),(.012,.003,.025),(30,40,69),yaw=j*39)
    b((1,.855,1.567),(.025,.029,.269),copper,'steel',yaw=13)
    for j in range(4):
        b((-1.31,.847+j*.051,1.71),(.377,.049,.355),paper if j%2 else iron,yaw=-7+j*4)
    for j in range(7):
        b((-.9+j*.048,1.04,1.648),(.017,.022,.091),copper if j==3 else dark)
    group.cable([(-.97,.976,1.8),(-1.11,.856,1.89),(-1.13,.843,2.13),
                 (-1.23,.065,2.25),(-1.35,.028,2.64),(-1.78,.024,2.756),(-1.89,.368,2.94)],.021)
    # Gooseneck reading lamp.
    b((1.352,.852,1.76),(.34,.059,.25),dark,'steel')
    group.cable([(1.35,.86,1.78),(1.35,1.4,1.81),(1.29,1.52,1.81),(1.18,1.56,1.81),
                 (1.,1.56,1.81),(.91,1.49,1.81)],.027,iron)
    b((.907,1.43,1.81),(.311,.131,.24),(53,98,79),'steel')
    prop(parent=w,model='cube',position=(.907,1.36,1.81),scale=(.273,.024,.22),
         shader=unlit_shader,color=color.rgb32(255,216,157))
    veil(w,(.9,1.327,1.73),.66,(255,182,94,85))
