"""An independent 3D title scene. No gameplay entities or collisions."""
from math import sin,cos,pi,exp
from random import Random
from functools import partial
from ursina import Entity, Mesh, Shader, Vec3, camera, scene, color, mouse
from ursina.shaders import unlit_shader

Node=partial(Entity,add_to_scene_entities=False)
vertex="""#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelMatrix;
in vec4 p3d_Vertex;
in vec4 p3d_Color;
out vec3 p;
out vec4 tint;
void main(){
 p=(p3d_ModelMatrix*p3d_Vertex).xyz;
 tint=p3d_Color;
 gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;
}
"""
sky=Shader(name='polar_title_sky',language=Shader.GLSL,vertex=vertex,fragment="""#version 130
uniform float title_time;
in vec3 p;
out vec4 result;
float hash(vec2 v){return fract(sin(dot(v,vec2(43.13,79.43)))*45123.23);}
float ridge(float x){
  float f=fract(x);return mix(hash(vec2(floor(x),3.)),hash(vec2(floor(x)+1.,3.)),f);
}
void main(){
  float x=p.x*.14;
  float h=p.y*.065;
  float t=title_time*.12;
  vec3 c=mix(vec3(.013,.039,.103),vec3(.31,.61,.74),exp(-max(0.,h)*4.1));
  float u=x+.094*sin(3.*x+t)+.02*sin(7.*x+t);
  float d=h-.323-.111*sin(u*1.38+t)-.085*cos(3.*u+.72*t);
  float ray=.58+.12*sin(56.*u)+.10*sin(121.*u)+.12*ridge(132.*u);
  c+=mix(vec3(.044,.72,.54),vec3(.39,.15,.72),smoothstep(.07,.47,d))
    *smoothstep(-.05,.025,d)*exp(-max(d,0.)*4.)*ray;
  c+=vec3(.07,.19,.27)*exp(-abs(d+.02)*12.);
  vec2 cell=p.xy*3.;
  c+=step(.94,hash(floor(cell)))*(1.-smoothstep(.025,.19,length(fract(cell)-.5)))*(.76+.21*sin(t*8.+cell.x));
  float r=length(p.xy-vec2(12.55,4.38));
  c+=vec3(.48,.355,.22)*exp(-.46*r);
  c=mix(c,vec3(1.,.952,.79),1.-smoothstep(.92,.98,r));
  for(int i=0;i<3;i++){
    float j=float(i);
    float a=x*(2.5+j*.8)+35.*j;
    float y=(.15*ridge(a)+.081*ridge(2.3*a)+.032*ridge(5.*a)+.008*ridge(19.*a))*(1.18-.28*j)-.016*j;
    if(h<y){
      vec3 stone=mix(vec3(.215,.37,.518),vec3(.045,.121,.19),j/2.);
      c=stone+vec3(.29,.38,.38)*smoothstep(.66,1.,h/(y+.002))*max(.13,ridge(a+.36));
    }
  }
  c+=vec3(.13,.24,.27)*exp(-24.*abs(h-.005));
  result=vec4(c,1.);
}
""")
water=Shader(name='polar_title_sea',language=Shader.GLSL,vertex=vertex,fragment="""#version 130
in vec3 p;
uniform float title_time;
out vec4 result;
void main(){
 float t=title_time;
 float w=sin(p.x*6.+t*.6+p.z*22.)*.55+sin(p.x*3.+p.z*45.-t*.71)*.41;
 float q=sin(w*3.+p.z*124.+t);
 float light=pow(max(0.,q),6.);
 vec3 c=mix(vec3(.017,.108,.184),vec3(.12,.34,.46),.45+.38*w);
 c+=vec3(.19,.78,.75)*light*(.21+.43*exp(-abs(p.x-.29*(p.z+5.))));
 float shimmer=p.x-.28*(p.z+4.9)+.072*w;
 c+=vec3(.78,.57,.30)*exp(-abs(shimmer)*9.)*(.32+.7*light);
 c+=vec3(.024,.19,.14)*exp(-abs(p.x+.12*(p.z+4.9))*.86)*(.5+.37*q);
 c=mix(c,vec3(.21,.41,.50),smoothstep(6.,37.,p.z));
 result=vec4(c,1.);
}
""")
floe=Shader(name='polar_title_ice',language=Shader.GLSL,vertex=vertex,fragment="""#version 130
in vec3 p;
in vec4 tint;
uniform float lateral;
out vec4 result;
float hash(vec2 v){return fract(sin(dot(v,vec2(13.7,17.3)))*13843.31);}
void main(){
 vec2 d=p.xz-vec2(lateral,.09);
 vec2 local=vec2(d.x*.71-d.y*.70,d.y*.71+d.x*.70);
 float occlusion=exp(-dot(local*vec2(1.83,1.02),local*vec2(1.83,1.02))*1.8);
 float cracks=pow(max(0.,1.-abs(sin(11.*p.x+4.*p.z+.5*sin(14.*p.z)+.17*sin(28.*p.x+sin(p.z*83.))))),26.);
 float veil=.07*hash(floor(p.xz*290.))+.02*sin(p.x*15.+46.*p.z);
 vec3 ice=tint.rgb*(.9+veil)+vec3(.08,.14,.17)*cracks;
 ice+=vec3(.03,.09,.14)*pow(.5+.5*sin(p.z*5.+sin(4.*p.x)),3.);
 float finShadow=exp(-dot((d-vec2(.33,-.192))*vec2(2.6,7.),(d-vec2(.33,-.192))*vec2(2.6,7.)));
 ice*=1.-min(.8,.81*occlusion+.5*finShadow);
 result=vec4(ice,1.);
}
""")
fur=Shader(name='moonlit_fur',language=Shader.GLSL,vertex=vertex,fragment="""#version 130
in vec3 p;
in vec4 tint;
out vec4 result;
void main(){
 vec3 n=normalize(cross(dFdx(p),dFdy(p)));
 vec3 eye=normalize(vec3(0.,1.21,-4.9)-p);
 if(dot(eye,n)<0.)n=-n;
 float diffuse=.5+.5*dot(n,normalize(vec3(-.49,.82,-.32)));
 float rim=pow(1.-max(0.,dot(eye,n)),3.);
 float fleck=fract(sin(dot(floor(p.xy*vec2(473.,260.))+p.z,vec2(23.12,77.6)))*8142.);
 vec3 c=tint.rgb*mix(vec3(.39,.57,.72),vec3(1.05,1.02,.96),diffuse);
 float chest=exp(-20.*(p.y-.31)*(p.y-.31)-9.*(p.z+.65)*(p.z+.65));
 c*=1.-.19*chest;
 c+=vec3(.16,.34,.38)*rim*max(0.,n.y+.3);
 c*=.95+.076*fleck;
 c*=.65+.35*smoothstep(.0,.18,p.y);
 result=vec4(c,1.);
}
""")

def ice_shelf(root,x,y,z,rx,rz,rng):
    v=[];cs=[]
    def tri(a,b,c,col):
        v.extend((a,b,c));cs.extend([color.rgb32(*col)]*3)
    ring=[]
    for i in range(21):
        a=pi*2*i/21
        factor=rng.uniform(.91,1.07)
        ring.append(Vec3(cos(a)*rx*factor,0,sin(a)*rz*factor))
    for i,b in enumerate(ring):
        a=ring[i-1]
        tri(Vec3(0,0,0),a,b,(161,208,230))
        lo=Vec3(0,-.046,0);base=Vec3(0,-.34,0)
        c=a*1.025+lo;d=b*1.025+lo
        tri(a,b,c,(122,191,219));tri(b,c,d,(119,183,216))
        shade=rng.randrange(75,110)
        tri(c,d,c+base,(27,shade,141));tri(d,c+base,d+base,(31,shade,144))
    return Node(parent=root,model=Mesh(vertices=v,colors=cs),position=(x,y,z),shader=floe,double_sided=True)

def skin(parent,profiles,shade=(246,243,225),sides=64):
    # Longitudinal rings taper continuously into the tail.
    verts=[];tints=[];tris=[]
    for j,(z,y,w,h) in enumerate(profiles):
        for i in range(sides):
            a=i*2*pi/sides
            verts.append((w*cos(a),y+h*sin(a),z))
            tint=.94+.054*max(0.,-sin(a))
            tints.append(color.rgb32(*(int(c*tint) for c in shade)))
            if j:
                k=j*sides+i;l=j*sides+(i+1)%sides
                tris.extend([(k,l,k-sides),(l,l-sides,k-sides)])
    return Node(parent=parent,model=Mesh(vertices=verts,triangles=tris,colors=tints),double_sided=True,shader=fur)

def ball(parent,p,sz,tint):
    return Node(parent=parent,position=p,model='sphere',scale=sz,shader=unlit_shader,color=color.rgb32(*tint))

def oval(parent,pos,radii,tint):
    x,y,z=radii
    rings=[]
    for j in range(29):
        a=(j/28-.5)*pi
        rings.append((z*sin(a),0,x*cos(a),y*cos(a)))
    o=skin(parent,rings,tint,40);o.position=pos
    return o

class PolarTitle:
    def __init__(self):
        self.root=Node(parent=scene,enabled=False)
        rng=Random(217)
        Node(parent=self.root,model='quad',z=40,scale=(96,58),shader=sky,double_sided=True)
        Node(parent=self.root,model='quad',position=(0,-.177,15),scale=(90,50),rotation_x=90,shader=water,double_sided=True)
        self.stage=Node(parent=self.root)
        ice_shelf(self.stage,0,0,.18,1.68,1.42,rng)
        for i in range(28):
            ice_shelf(self.root,rng.uniform(-10,11),rng.uniform(-.145,-.085),rng.uniform(3.4,22),rng.uniform(.37,1.9),rng.uniform(.32,1.04),rng)
        self.build_pup()
        from weather import Weather
        self.snow=Weather(self.root,'snow')
        self.root.set_shader_input('title_time',0.)
        self.root.set_shader_input('lateral',1.)
    def build_pup(self):
        self.pup=Node(parent=self.stage,rotation_y=46)
        self.stage.rotation_z=.21
        self.trunk=skin(self.pup,[(-.81,.367,.01,.01),(-.755,.364,.205,.212),(-.62,.375,.337,.308),
            (-.455,.372,.418,.35),(-.24,.368,.481,.366),(.0,.358,.503,.37),(.23,.338,.488,.345),
            (.48,.298,.435,.308),(.71,.238,.363,.247),(.91,.186,.259,.167),(1.13,.136,.17,.12),(1.29,.14,.02,.035)])
        self.head=Node(parent=self.pup,position=(0,.611,-.56),rotation_y=-30)
        oval(self.head,(0,0,0),(.447,.41,.404),(251,247,228))
        self.eyes=[]
        self.flippers=[]
        for sign in (-1,1):
            flipper=skin(self.pup,[(-.14,.17,.03,.02),(.02,.16,.15,.09),(.27,.09,.155,.07),(.53,.055,.104,.045),(.67,.047,.012,.012)],(187,211,215),24)
            flipper.position=(sign*.385,0,-.38);flipper.rotation_y=sign*46
            self.flippers.append(flipper)
            tail=skin(self.pup,[(0,.135,.035,.04),(.18,.127,.115,.063),(.35,.154,.16,.07),(.51,.208,.109,.047),(.545,.22,.02,.011)],(174,202,213),24)
            tail.position=(sign*.063,0,.975);tail.rotation_y=sign*24
            eye=Node(parent=self.head,position=(sign*.238,.061,-.336))
            ball(eye,(0,0,0),(.139,.162,.101),(10,22,34))
            ball(eye,(-.015,.039,-.041),(.035,.035,.023),(251,255,253))
            ball(eye,(.025,-.026,-.044),(.012,.012,.01),(127,222,242))
            self.eyes.append(eye)
            oval(self.head,(sign*.083,-.079,-.366),(.132,.112,.101),(255,247,220))
            for i in range(4):
                ball(self.head,(sign*(.11+i%2*.036),-.08-(i//2)*.028,-.463+i%2*.015),(.012,.012,.01),(85,85,81))
            for i in range(4):
                x0=sign*.125; yy=-.078-i*.017
                points=[(x0,yy,-.464),(sign*.266,yy+.013-i*.009,-.47),(sign*(.422+i*.018),yy-.008-i*.027,-.402)]
                Node(parent=self.head,model=Mesh(vertices=points,mode='line',thickness=1),shader=unlit_shader,color=color.rgb32(170,186,181))
        ball(self.head,(0,-.014,-.454),(.147,.095,.086),(29,34,41))
        ball(self.head,(-.012,.011,-.488),(.041,.012,.012),(108,119,122))
        Node(parent=self.head,model=Mesh(vertices=[(0,-.042,-.473),(0,-.122,-.46),(0,-.145,-.454)],mode='line',thickness=2),shader=unlit_shader,color=color.rgb32(84,76,68))

    def update(self,t,g):
        w=camera.aspect_ratio
        camera.position=(0,1.22,-4.9)
        camera.rotation=(6.55,0,0)
        self.stage.x=.986
        self.stage.scale=min(1.05,1.862/w)
        self.stage.y=.014*sin(.91*t)
        self.stage.rotation_z=.48*sin(.67*t)
        self.root.set_shader_input('title_time',float(t))
        self.root.set_shader_input('lateral',float(self.stage.x))
        gaze=0 if g['SMOKE'] or not g['settings']['effects'] else max(-1,min(1,mouse.x*1.5))
        self.head.rotation_y+=(-31+5*sin(.77*t)-7*gaze-self.head.rotation_y)*.14
        self.head.rotation_z=-5+3.8*sin(1.1*t)
        self.head.y=.61+.013*sin(2.1*t)
        self.trunk.scale_y=1+.023*sin(t*2.1)
        blink=max(0,1-abs(t%5.7-3.6)*9.)
        for eye in self.eyes:eye.scale_y=1-.95*blink
        for i,flipper in enumerate(self.flippers):flipper.rotation_x=-2+1.7*sin(t*1.8+i)
        self.snow.update(camera,g['settings']['effects'])

