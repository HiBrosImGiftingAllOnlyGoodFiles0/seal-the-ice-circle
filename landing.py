"""One reusable walkable stair run and a sliding-door lift."""
from random import Random
from math import sin,cos,exp,pi
from ursina import Text,color,Vec3
from ursina.shaders import unlit_shader
from interior import Batch
from polar_light import veil

def sign(w,txt,x,y,z,size,tint=(225,216,180)):
    return Text(parent=w,text=txt,origin=(0,0),position=(x,y,z),scale=size,
                color=color.rgb32(*tint),double_sided=True)

def build(route):
    g=route.g;w=g['world'];prop=g['Prop'];r=Random(19)
    group=Batch(w);b=group.box
    def solid(pos,size,tint,kind='wall'):
        b(pos,size,tint,kind)
        prop(parent=w,position=pos,scale=size,collider='box')
    plaster=(189,178,153);paint=(87,124,116);iron=(98,94,83);rubber=(39,41,39)
    solid((0,-.1,-1.25),(9,.2,6.5),(152,151,134),'tile')
    solid((0,3.29,-1.25),(9,.18,6.5),plaster)
    solid((0,1.6,-4.48),(9,3.2,.16),plaster)
    for x in (-4.48,4.48):
        solid((x,1.6,-1.25),(.16,3.2,6.5),plaster)
        b((x*.98,.69,-1.25),(.04,1.38,6.5),paint,'wall')
        b((x*.97,.06,-1.25),(.04,.12,6.5),rubber)
        for i in range(3):
            b((x*.968,1.07+i*.11,-2.74),(.07,.055,3.12),iron,'steel')
    for x,width in ((-1.51,1.22),(2.7,3.6)):
        solid((x,1.6,2.03),(width,3.2,.16),plaster)
        b((x,.7,1.94),(width,1.4,.04),paint,'wall')
        for y in (.08,1.4):b((x,y,1.91),(width,.058,.06),rubber)
    solid((0,2.82,2.03),(1.84,.76,.16),plaster)
    # The steps have independent collisions. All visible surfaces share five meshes.
    for i in range(20):
        y=(i+1)*.16;z=2.16+i*.32
        solid((-3.26,y-.09,z),(2.29,.18,.32),(144,139,128),'tile')
        b((-3.26,y-.018,z-.155),(2.29,.035,.018),(171,151,99),'steel')
        if i%3==0:b((-2.27,y+.5,z),(.038,1,.038),iron,'steel')
    group.cable([(-2.27,1.05,2),(-2.27,4.25,8.4)],.041,(126,87,51))
    solid((-3.26,3.1,9.18),(2.29,.2,1.56),plaster,'tile')
    for x in (-4.48,-2.04):
        solid((x,3,5.97),(.16,7,7.94),plaster)
        for i in range(20):
            b((x+(.089 if x<-3 else -.089),.86+i*.16,2.16+i*.32),(.025,1.4,.321),paint,'wall')
    b((-3.26,6.58,6),(2.4,.18,8),plaster,'wall')
    b((-3.26,4.79,9.93),(2.4,3.6,.14),paint,'wall')
    route.next_floor=sign(w,'02',-3.26,4.78,9.84,16)
    # The return wall is visible when the doors close and when the player turns around.
    for x in (-2.9,0.,2.9):
        b((x,1.13,-4.345),(1.57,2.29,.14),(64,54,42),'oak')
        b((x,1.1,-4.24),(1.37,2.2,.095),(119,93,68),'oak')
        for y in (.52,1.58):
            b((x,y,-4.178),(1.1,.81,.044),(93,78,62),'oak')
        b((x,1.57,-4.135),(.08,.08,.045),iron,'steel')
        b((x+.517,1.03,-4.112),(.1,.31,.068),(152,114,65),'steel')
        b((x+.43,1.04,-4.042),(.26,.055,.071),(204,172,97),'steel')
        b((x,.018,-3.78),(1.54,.034,.73),(82,71,53),'cloth')
        num=sign(w,str(217+round(x/2.9)),x,1.88,-4.13,4)
        num.rotation_y=180
    b((0,2.6,-4.24),(.52,.171,.16),iron,'steel')
    prop(parent=w,model='cube',scale=(.4,.087,.02),position=(0,2.58,-4.15),color=color.rgb32(255,198,112),shader=unlit_shader)
    for i in range(6):
        b((1.46+i*.041,1.12,-4.26),(.026,2.24,.025),iron,'steel')
    b((1.55,1.73,-4.12),(.605,.74,.23),(136,143,131),'steel')
    for i in range(4):b((1.55,1.94-i*.048,-3.99),(.43,.019,.03),rubber)
    for x in (1.37,1.48,1.59,1.7):b((x,1.55,-3.98),(.056,.121,.042),rubber)
    # A high landing light grazes the edges of the treads.
    b((-3.26,5.67,9.77),(1.68,.196,.19),iron,'steel')
    prop(parent=w,model='cube',scale=(1.53,.12,.04),position=(-3.26,5.62,9.66),color=color.rgb32(200,218,220),shader=unlit_shader)
    group.cable([(4.24,2.97,-4),(4.24,2.86,1.75),(2.,2.89,1.75),(.21,2.92,1.75),(.21,2.78,1.75)],.019)
    for i in range(45):
        b((r.uniform(1.15,4.2),r.uniform(.18,1.35),1.915),(r.uniform(.018,.08),r.uniform(.005,.027),.007),(88,88,74))
    # Flight lights, individual steel cabinet doors and enamel numbering.
    for x,y,z in ((0,3.1,-.2),(-3.23,5.86,6.65),(0,2.59,3.15)):
        b((x,y,z),(1.35,.09,.29),iron,'steel')
        prop(parent=w,position=(x,y-.058,z),model='cube',scale=(1.16,.036,.19),shader=unlit_shader,color=color.rgb32(232,229,199))
        veil(w,(x,y-.14,z),(2.5,.84),(219,221,183,55))
    b((2.86,1.46,1.79),(2.49,1.46,.27),iron,'steel')
    for j in range(3):
        for i in range(4):
            x=1.99+i*.58;y=1.94-j*.48
            if (i,j)==(1,1):continue
            b((x,y,1.635),(.555,.45,.042),(121,141,136),'steel')
            b((x,y+.079,1.608),(.366,.037,.019),rubber)
            b((x+.187,y-.078,1.6),(.04,.04,.03),(216,172,78))
    route.flap=prop(parent=w,position=(2.57,1.23,1.59))
    prop(parent=route.flap,model='cube',scale=(.548,.44,.039),y=.22,color=color.rgb32(194,124,52),shader=unlit_shader)
    route.mail=sign(route.flap,'217',0,.24,-.026,4)
    route.note=prop(parent=w,model='cube',scale=(.32,.011,.205),color=color.rgb32(218,204,170),enabled=False,shader=unlit_shader)
    route.number=sign(w,'01',-1.54,1.9,1.92,14)
    # Lift interior and door channels
    solid((0,-.08,3.27),(2.46,.16,2.6),iron,'tile')
    solid((0,1.3,4.52),(2.5,2.6,.13),iron,'steel')
    solid((0,2.69,3.24),(2.52,.14,2.6),plaster)
    for s in (-1,1):
        solid((s*1.22,1.3,3.26),(.11,2.6,2.57),iron,'steel')
        b((s*1.118,.93,3.39),(.066,.06,1.81),(178,159,123),'steel')
        b((s*.96,1.24,1.88),(.138,2.48,.19),iron,'steel')
        b((s*.71,1.29,4.444),(.44,2.54,.036),(152,116,88),'oak')
    b((0,2.51,1.88),(2.06,.14,.2),iron,'steel')
    b((0,2.776,1.903),(.81,.34,.1),rubber)
    b((0,1.69,4.423),(1.01,.46,.06),rubber)
    b((0,1,4.36),(2.1,.054,.073),(172,157,127),'steel')
    for j in range(3):
        for i in range(3):
            b((.16*(i-1),1.318-j*.126,4.386),(.102,.096,.058),(162,147,107),'steel')
    route.outer=sign(w,'--',0,2.78,1.843,6,(249,132,48))
    route.inner=sign(w,'--',0,1.71,4.382,6,(249,157,64))
    route.panels=[]
    for s in (-1,1):
        panel=prop(parent=w,position=(s*.45,1.22,2.02))
        m=Batch(panel)
        m.box((0,0,0),(.896,2.44,.069),(149,154,150),'steel')
        m.box((-s*.419,0,-.037),(.029,2.44,.02),rubber)
        for i in range(6):m.box((0,-.65+i*.056,-.038),(.38,.015,.013),rubber)
        m.build(g);route.panels.append(panel)
    route.gate=prop(parent=w,position=(0,1.2,2.02),scale=(1.82,2.4,.1),collider='box')
    group.build(g)
def animate(route,t,dt):
    for s,p in zip((-1,1),route.panels):p.x=s*(.45+.94*route.open)
    if route.post_time is not None:
        a=t-route.post_time
        route.flap.rotation_x=-99*(1-exp(-4*a)*cos(9*a))
        if a>.28:
            u=a-.28;route.note.enabled=u<1.25
            if u>=1.25:return
            route.note.position=(2.57+.11*sin(min(1,u)*4),max(.021,1.48+.29*u-2.45*u*u),1.44-min(1,u)*.79)
            if u>.58:
                v=min(1.,(u-.58)/.66)
                route.note.position=route.note.position*(1-v)+route.g['player'].position*v+Vec3(0,1.25*v,0)
            route.note.rotation=(sin(10*u)*33*max(0,1-u),34*min(u,1),cos(u*11)*15*max(0,1-u))

