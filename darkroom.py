"""Chapter IX. A print from the room the player woke up in."""
from math import sin, pi, cos
from ursina import Shader, color, camera, scene, Vec2, Vec4, Vec3, lerp
from ursina.shaders import unlit_shader
from interior import Batch
from landing import sign
from night_scenes import ease
from polar_light import veil

PRINT = Shader(name='silver_halide',language=Shader.GLSL,vertex="""#version 130
uniform mat4 p3d_ModelViewProjectionMatrix;
in vec4 p3d_Vertex;
in vec2 p3d_MultiTexCoord0;
out vec2 st;
void main(){st=p3d_MultiTexCoord0;gl_Position=p3d_ModelViewProjectionMatrix*p3d_Vertex;}
""",fragment="""#version 130
uniform sampler2D p3d_Texture0;
uniform vec4 film;
uniform vec4 environment;
in vec2 st;
out vec4 fragColor;
float grain(vec2 p){vec3 v=fract(p.xyx*vec3(.113,.103,.097));v+=dot(v,v.yzx+32.);return fract((v.x+v.y)*v.z);}
void main(){
    float t=environment.x;
    vec2 p=st-.5;
    float fleck=grain(floor(st*vec2(840.,480.)));
    float y=.77-.83*film.w+.015*sin(st.x*14.+t*1.3)+.006*cos(44.*st.x+t);
    float water=1.-smoothstep(y-.005,y+.005,st.y);
    vec2 u=st+water*vec2(.011*sin(t*1.7+st.y*70.),.009*sin(st.x*19.+t));
    float rad=film.y*.027;
    vec3 rgb=texture(p3d_Texture0,u).rgb;
    if(rad>.001){
        vec3 blur=vec3(0.);
        for(int i=0;i<8;++i){
            float a=float(i)*.7854;
            blur+=texture(p3d_Texture0,u+vec2(cos(a),sin(a))*rad).rgb;
        }
        rgb=mix(rgb,blur*.125,.85);
    }
    float silver=dot(rgb,vec3(.299,.587,.114));
    vec3 paper=vec3(.91,.82,.67);
    vec3 photo=mix(vec3(.015,.044,.067),vec3(.96,.91,.74),smoothstep(.036,.83,silver));
    photo*=mix(vec3(1.),vec3(.38,.72,.83),water);
    photo+=vec3(.14,.26,.32)*exp(-175.*abs(st.y-y));
    // The west window turns gold as the water line retreats.
    float sun=exp(-dot((st-vec2(.815,.886))*vec2(6.,4.),(st-vec2(.815,.886))*vec2(6.,4.)));
    vec3 day=rgb*vec3(1.19,1.14,1.07)+vec3(1.,.72,.38)*sun*.87;
    day+=vec3(.21,.15,.073)*smoothstep(.03,.78,st.x);
    photo=mix(photo,day,film.w);
    vec3 negative=(1.-.9*silver)*vec3(.98,.37,.15);
    float develop=smoothstep(-.21,.12,film.z*1.38-.26-st.y+.045*sin(st.x*16.+3.*st.y)+.026*fleck);
    vec3 col=mix(vec3(.104,.028,.016),negative,film.x);
    col=mix(col,photo,develop);
    vec2 edge=min(st,1.-st);
    if(min(edge.x*1.78,edge.y)<.025)col=paper*(.37+.55*film.z);
    col*=1.-dot(p,p)*.74;
    fragColor=vec4(col+vec3(.057*(fleck-.5)),1.);
}
""")

class Darkroom:
    def __init__(self,ep):
        self.ep=ep
        self.g=g=ep.g
        ep.blank()
        ep.mode('darkroom')
        ep.grade((1.,1.,1.))
        ep.memory=ep.shift=None
        g['teleport']((0,.02,-1.87))
        g['player'].camera_pivot.rotation_x=5
        self.stage=0
        self.focus=1
        self.changed=0.
        self.printing=0.
        self.cue=0
        scene.set_shader_input('mist_color',Vec4(.045,.02,.02,.35))
        scene.set_shader_input('mist_range',Vec2(3.,9.))
        scene.set_shader_input('print_light',0.)
        self.build()
        g['sound']('shaft',True)
        g['sound']('rustle')

    def build(self):
        g=self.g;w=g['world'];prop=g['Prop']
        from airborne import drift
        drift(g,(0,1.56,.72),(6,2.8,4.3,.024),(1.,.51,.38),.54,262)
        group=Batch(w);b=group.box
        dark=(51,57,59);glass=(86,114,105);cream=(208,203,181);brass=(201,135,73)
        def solid(pos,size,tint,kind):
            b(pos,size,tint,kind)
            prop(parent=w,position=pos,scale=size,collider='box')
        solid((0,-.10,0),(6.4,.2,6.2),(125,134,132),'tile')
        solid((0,3.19,0),(6.4,.2,6.2),dark,'wall')
        for s in (-1,1):
            solid((s*3.14,1.55,0),(.12,3.1,6.2),(133,122,103),'wall')
            solid((0,1.55,s*3.04),(6.4,3.1,.12),(142,138,123),'wall')
            b((s*3.052,.68,.0),(.045,1.36,5.94),glass,'tile')
            for j in range(3):
                x=s*(2.56+j*.13)
                group.cable([(x,.1,2.82),(x,2.81,2.82),(x,2.93,2.73),(x,2.93,-2.94)],.029,dark)
            for i in range(6):
                z=-2.42+.87*i
                b((s*2.695,2.876,z),(.48,.038,.057),cream,'steel')
            # Safelight housings and drying lines.
            x=s*2.28
            b((x,2.51,2.804),(.4,.56,.21),dark,'steel')
            prop(parent=w,model='cube',shader=unlit_shader,position=(x,2.51,2.68),
                 scale=(.265,.408,.07),color=color.rgb32(255,56,16))
            veil(w,(x,2.51,2.54),1.33,(255,48,12,134))
            for i in range(4):b((x,2.354+i*.1,2.629),(.32,.019,.021),dark)
            for j in range(2):
                points=[(s*2.84,2.36-.55*j-.16*sin(i*pi/8),-2.63+.628*i) for i in range(9)]
                group.cable(points,.012,dark)
                for i,(xx,y,z) in enumerate(points[1:-1]):
                    b((xx,y-.188,z),(.017,.358,.461),cream)
                    b((xx-s*.011,y-.163,z),(.013,.264,.407),(61+i*7,83,87))
                    b((xx,y-.02,z),(.052,.087,.061),brass,'oak')
        solid((0,.79,2.279),(5.99,.136,1.167),(181,139,97),'oak')
        for x in (-2.42,-1.63,1.63,2.42):
            b((x,.366,2.37),(.73,.732,.94),glass,'steel')
            for j in range(3):
                b((x,.14+j*.222,1.889),(.68,.186,.044),dark,'steel')
                b((x,.171+j*.222,1.838),(.256,.028,.064),cream,'steel')
        # A backlit contact sheet, the enlarger and its focus barrel.
        b((0,1.972,2.803),(2.95,1.747,.14),dark,'steel')
        self.image=prop(parent=w,model='quad',scale=(2.78,1.565),position=(0,1.979,2.712),
                        shader=PRINT,double_sided=True)
        g['apply_tex'](self.image,'assets/surfaces/negative.png')
        self.image.set_shader_input('film',Vec4(0.,.5,0.,0.))
        sign(w,'0 5    /    0 2 : 1 6',0,1.142,2.695,2.5,(225,173,126))
        b((-1.973,.902,2.127),(.92,.073,.722),cream,'steel')
        b((-1.973,1.363,2.436),(.073,.943,.074),cream,'steel')
        b((-1.973,1.726,2.215),(.42,.356,.48),dark,'steel')
        b((-1.973,1.92,2.215),(.326,.044,.396),glass,'steel')
        b((-1.973,1.547,2.076),(.654,.038,.239),brass,'steel')
        for j in range(6):
            b((-1.973,1.343+j*.033,2.076),(.216+j*.014,.029,.212+j*.014),dark if j%2 else glass,'steel')
        self.bulb=prop(parent=w,model='cube',position=(-1.973,1.319,2.076),scale=(.175,.021,.175),
                       color=color.rgb32(255,192,104),shader=unlit_shader,enabled=False)
        self.glow=veil(w,(-1.97,1.13,2.08),(.36,.49),(255,176,84,118))
        self.glow.enabled=False
        # The printing trays, labelled bottles and the intercom under the photograph.
        for x in (1.53,2.403):
            b((x,.906,2.147),(.79,.088,.622),cream,'steel')
            b((x,.956,2.147),(.74,.014,.586),glass,'steel')
            for s in (-1,1):
                b((x+s*.38,.975,2.147),(.042,.085,.623),cream,'steel')
                b((x,.975,2.147+s*.297),(.779,.085,.041),cream,'steel')
        for i in range(6):
            x=1.39+i*.263
            h=.26+.102*sin(2*i)**2
            b((x,.862+h/2,2.623),(.19,h,.156),glass if i%2 else brass,'steel')
            b((x,.902+h,2.623),(.113,.082,.105),dark)
            b((x,.941+h/4,2.539),(.145,.092,.016),cream)
        self.paper=prop(parent=w,model='cube',position=(1.53,.972,2.14),scale=(.558,.009,.413),
                        rotation_y=-7,enabled=False,color=color.rgb32(220,195,148),shader=unlit_shader)
        b((0,.982,1.98),(.631,.243,.32),glass,'steel')
        for i in range(7):b((-.091,.904+i*.026,1.811),(.308,.012,.021),dark)
        self.button=prop(parent=w,model='cube',position=(.193,.982,1.801),scale=(.084,.091,.042),
                         color=color.rgb32(90,39,21),shader=unlit_shader)
        group.cable([(-.315,1.,1.99),(-.48,.906,1.93),(-.7,.876,1.83),(-.85,.86,1.62),
                     (-.84,.47,1.631),(-.799,.058,1.915),(-.783,.035,2.976)],.017,dark)
        group.build(g)

    def near(self,x):
        p=self.g['player']
        return (p.x-x)**2+(p.z-1.63)**2<1.37**2

    def input(self,key):
        g=self.g
        if g['phase']!='darkroom':return
        if self.stage==0 and self.near(-1.97) and key=='e':
            self.stage=1
            self.bulb.enabled=self.glow.enabled=True
            g['sound']('tape')
        elif self.stage==1 and self.near(-1.97) and key in ('q','e'):
            self.focus=(self.focus+(1 if key=='e' else -1))%5
            g['sound']('latch')
            if self.focus==3:
                self.stage=2
                g['sound']('echo1')
        elif self.stage==2 and self.near(1.7) and key=='e':
            self.stage=3
            self.bulb.enabled=self.glow.enabled=False
            self.paper.enabled=True
            g['sound']('water')
        elif self.stage==4 and self.near(0) and key=='e':
            self.stage=5
            self.start_pos=camera.world_position
            self.start_rot=camera.world_rotation
            self.ep.mode('call_home')
            camera.position=self.start_pos
            camera.rotation=self.start_rot
            g['sound']('echo2')
        else:return
        self.changed=g['elapsed']

    def tick(self,t,dt):
        ep=self.ep;L=ep.tr
        chapter=L('IX   /   ПЯТЫЙ СНИМОК','IX   /   THE FIFTH PRINT')
        age=t-self.changed
        if self.stage==3:
            self.printing=ease(age/3.4)
            self.paper.color=lerp(color.rgb32(220,195,148),color.rgb32(54,69,75),self.printing)
            if age>=3.4:
                self.stage=4
                self.changed=t
                self.g['sound']('echo0')
                self.button.color=color.rgb32(96,245,173)
        dawn=ease((t-2.)/4.) if self.stage==5 else 0.
        self.image.set_shader_input('film',Vec4(float(self.stage>=1),abs(self.focus-3)*.56,self.printing,dawn))
        scene.set_shader_input('print_light',self.printing+dawn)
        if self.stage==5:
            u=ease(t/2.26)
            camera.position=lerp(self.start_pos,Vec3(0,1.94,.86),u)
            camera.rotation=lerp(self.start_rot,Vec3(0,round(self.start_rot.y/360)*360,0),u)
            camera.fov=90.-16.*u
            if t>=2.3 and not self.cue:
                self.g['sound']('latch')
                self.cue=1
            line=(L('«Проснись. Убери телефон из-под подушки».','“Wake up. Take the phone out from under your pillow.”')
                  if t<3.4 else L('В трубке щёлкнул выключатель. Вода отступила.','A switch clicked on the line. The water receded.'))
            ep.text('','',line,'')
            ep.lid(ease((t-6.2)/1.3))
            if t>=7.75:ep.end('print')
            return
        ep.lid(1.-ease(t/.73))
        goal,hint,msg='','',''
        if self.stage==0:
            goal=L('Вставь плёнку','Insert the film')
            hint=L('[E]  Вставить плёнку','[E]  Insert film') if self.near(-1.97) else L('Фотоувеличитель слева','Enlarger on the left')
            if t<6:msg=L('У телевизора было четыре снимка. В конверте остался пятый кадр.','Four prints by the TV. A fifth frame in the envelope.')
        elif self.stage==1:
            goal=L('Настрой резкость','Focus the lens')
            hint=L('[Q / E]  Фокус','[Q / E]  Focus')+f'   {self.focus+1} / 5' if self.near(-1.97) else L('Вернись к увеличителю слева','Return to the enlarger on the left')
            msg=L('На кольце царапина у четвёртой отметки.','A scratch marks the fourth notch.')
        elif self.stage==2:
            goal=L('Прояви снимок','Develop the print')
            hint=L('[E]  Опустить в проявитель','[E]  Dip in developer') if self.near(1.7) else L('Лотки справа','Trays on the right')
            msg=L('Это моя спальня. Снимали со стороны двери.','My bedroom. Taken from the doorway.')
        elif self.stage==3:
            goal=L('На бумаге проступает вода','Water seeps across the print')
        else:
            goal=L('Позвони домой','Call home')
            hint=L('[E]  Вызвать квартиру 217','[E]  Call apartment 217') if self.near(0) else L('Зелёная кнопка под снимком','Green button beneath the print')
            msg=L('02:16. До будильника ещё минута. Я могу себя разбудить.','02:16. One minute before the alarm. I can wake myself up.')
        ep.text(goal,hint,msg,chapter)
