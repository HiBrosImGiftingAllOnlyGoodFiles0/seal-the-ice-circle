from pathlib import Path
import math, random, os, sys
import time as wall_clock
from game_settings import load_settings, write_settings
os.chdir(Path(__file__).resolve().parent)
from panda3d.core import loadPrcFileData, Filename, WindowProperties
# Carry the PE artwork over to Panda's own top-level window.
launch_root=Path(sys.executable).parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parent
window_icon=launch_root/'launcher'/'icon.ico'
loadPrcFileData("", "sync-video false\nclock-mode limited\nclock-frame-rate 60\n")
BENCH_SIZE=(3440,1440) if '--ultrawide' in sys.argv else (960,540)
if '--serial' not in sys.argv and ('--smoke-test' not in sys.argv or '--bench' in sys.argv or '--pipeline' in sys.argv): loadPrcFileData('', 'threading-model Cull/Draw')
SMOKE = '--smoke-test' in sys.argv
if SMOKE:
    smoke_display = 'pandagl' if sys.platform == 'win32' else 'p3headlessgl'
    loadPrcFileData('', f'window-type offscreen\naudio-library-name null\nload-display {smoke_display}\nwin-size {BENCH_SIZE[0]} {BENCH_SIZE[1]}\n')
    import screeninfo
    screeninfo.get_monitors=lambda: [screeninfo.Monitor(x=0,y=0,width=BENCH_SIZE[0],height=BENCH_SIZE[1],is_primary=True)]
from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
app=Ursina(window_type='offscreen' if SMOKE else 'onscreen', development_mode=False,vsync=False,size=BENCH_SIZE if SMOKE else (1280,720))
if not SMOKE and sys.platform=='win32' and window_icon.is_file():
    props=WindowProperties()
    props.setIconFilename(Filename.fromOsSpecific(str(window_icon)))
    app.win.requestProperties(props)
if SMOKE:
    camera.ui_lens.set_film_size(camera._ui_size*.5*16/9,camera._ui_size*.5)
    type(mouse).locked=property(lambda self:getattr(self,'_locked',False),lambda self,value:setattr(self,'_locked',value))
window.title='Seal: The Ice Circle | Beta 0.9.1 Ember'; window.color=color.black; window.fps_counter.enabled=False
camera.clip_plane_far=150
camera.clip_plane_near = .047
for debug_name in ("entity_counter","collider_counter","exit_button"):
    debug_widget=getattr(window,debug_name,None)
    if debug_widget is not None: debug_widget.enabled=False
P='resources/models/ps1/'
# Load OBJ directly into complete, material-separated meshes.
ROOT=Path(__file__).resolve().parent
S='resources/models/animals/'; B='resources/models/furniture/'; L='resources/models/liminal/'
from collections import defaultdict
from functools import lru_cache
from panda3d.core import Texture as PandaTexture
from ursina.shaders import unlit_shader
from world_atmosphere import world_shader
from bath_ripples import bath_water_shader
from ice_encounter import IceEncounter
from story_stations import StoryStations, STATIONS
from localization import configure, translate, source_text
from knife_material import knife_shader
from apartment_details import ApartmentDetails
from aftermath import Aftermath
from reflections import Bathroom
from polar_light import Lighting,quality
from interior import appliances,dress
from functools import partial
from weakref import WeakKeyDictionary
from panda3d.core import TexturePool
# Animated by the game or fixed in place. These have no Python update callbacks.
Prop=partial(Entity,add_to_scene_entities=False)
surfaces=WeakKeyDictionary()
kinds={'boards':1,'wall':2,'steel':3,'cloth':4,'ice':5,'oak':6,'tile':7,'char':8}
aliases={'floor_liminal.png':'boards','wall_liminal.png':'wall','wood_liminal.png':'oak','enamel_033.png':'steel','cloth_liminal.png':'cloth','ice_liminal.png':'ice','tile_512.jpg':'tile'}
def surface(e,kind):
    surfaces[e]=kind
    e.model.setTexture(material(kind),10)
    e.set_shader_input('finish',kinds[kind])
    e.set_shader_input('rough_map',material(kind+'_rough'))
    e.set_shader_input('normal_map',material(kind+'_normal'))

@lru_cache(None)
def material(kind):
    from panda3d.core import Filename
    path=ROOT/'assets'/'surfaces'/f"{kind}_{settings['textures']}.jpg"
    # Prefer a relative asset path, including for installs in Unicode folders.
    t=app.loader.loadTexture(Filename.fromOsSpecific(str(path.relative_to(ROOT))))
    t.setMinfilter(PandaTexture.FT_linear_mipmap_linear)
    t.setMagfilter(PandaTexture.FT_linear)
    t.setAnisotropicDegree(4)
    return t

def apply_relief():
    scene.set_shader_input('relief',{'off':0.,'medium':.91,'high':1.46}[settings['relief']])

def refresh_maps():
    apply_relief()
    scene.set_shader_input('burnt',material('char'))
    scene.set_shader_input('rough_map',material('wall_rough'))
    scene.set_shader_input('normal_map',material('wall_normal'))
    scene.set_shader_input('penumbra',texload('assets/surfaces/penumbra.png'))
    for e,k in list(surfaces.items()):
        if not e.is_empty() and e.model: surface(e,k)
        else: surfaces.pop(e,None)

def dispose_tree(e):
    if not e or e.is_empty(): return
    for child in list(e.children): dispose_tree(child)
    surfaces.pop(e,None)
    destroy(e)

@lru_cache(None)
def texload(name):
    path=ROOT/name
    if not path.is_file(): raise FileNotFoundError(path)
    from panda3d.core import Filename
    tex=app.loader.loadTexture(Filename.fromOsSpecific(str(path)))
    if tex is None: raise RuntimeError(f'Cannot load texture {path}')
    tex.setMinfilter(PandaTexture.FT_linear_mipmap_linear); tex.setMagfilter(PandaTexture.FT_linear); tex.setAnisotropicDegree(4)
    return tex

def apply_tex(e,name):
    kind=aliases.get(Path(name).name)
    if kind and e.shader==world_shader:
        surface(e,kind)
    else: e.model.setTexture(texload(name),10)

@lru_cache(None)
def geometry(name):
    path=ROOT/name; verts=[]; uv=[]; groups=defaultdict(list); mats={}; material=''
    def idx(n,arr): return int(n)-1 if int(n)>0 else len(arr)+int(n)
    for line in path.read_text().splitlines():
        t=line.split()
        if not t: continue
        if t[0]=='v': verts.append(tuple(map(float,t[1:4])))
        elif t[0]=='vt': uv.append(tuple(map(float,t[1:3])))
        elif t[0]=='mtllib':
            mp=path.parent/' '.join(t[1:])
            if mp.exists():
                for row in mp.read_text().splitlines():
                    q=row.split()
                    if not q: continue
                    if q[0]=='newmtl': m=' '.join(q[1:]); mats[m]={}
                    elif q[0]=='Kd': mats[m]['rgb']=tuple(map(float,q[1:4]))
                    elif q[0]=='map_Kd': mats[m]['tex']=str((mp.parent/' '.join(q[1:])).relative_to(ROOT))
        elif t[0]=='usemtl': material=' '.join(t[1:])
        elif t[0]=='f':
            corners=[]
            for token in t[1:]:
                q=token.split('/'); v=verts[idx(q[0],verts)]; u=uv[idx(q[1],uv)] if len(q)>1 and q[1] else (v[0],v[2]); corners.append((v,u))
            for j in range(1,len(corners)-1): groups[material].extend((corners[0],corners[j+1],corners[j]))
    width=1.05 if name.endswith('Cute-Seal.obj') else 2.5 if name.endswith('/bath.obj') else None
    if width:
        lo=[min(v[i] for v in verts) for i in range(3)]; hi=[max(v[i] for v in verts) for i in range(3)]; k=width/max(hi[0]-lo[0],hi[2]-lo[2]); c=((lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2)
    else: k=1; c=(0,0,0)
    return [( [( (v[0]-c[0])*k,(v[1]-c[1])*k,-(v[2]-c[2])*k) for v,u in corners], [u for v,u in corners],mats.get(m,{}) ) for m,corners in groups.items()]
def handmade(name,pos,size,rot=0,solid=False):
    path='resources/models/handmade/'+name+'.obj'
    groups=geometry(path)
    points=[v for vs,_,_ in groups for v in vs]
    lo=[min(v[i] for v in points) for i in range(3)]
    hi=[max(v[i] for v in points) for i in range(3)]
    root=Prop(parent=world,position=pos,rotation_y=rot,scale=size)
    for vs,uv,mat in groups:
        normalized=[tuple((v[i]-(lo[i]+hi[i])/2)/max(.0001,hi[i]-lo[i]) for i in range(3)) for v in vs]
        rgb=mat.get('rgb',(.6,.6,.6))
        tint=tuple(int(c*(.78+.22*rgb[i])) for i,c in enumerate((210,194,169)))
        e=Prop(parent=root,model=Mesh(vertices=normalized,uvs=uv,mode='triangle'),color=color.rgb32(*dim(tint)),shader=world_shader,double_sided=True)
        if name=='table_squareform': apply_tex(e,P+'wood_liminal.png')

    if solid:
        from ursina.collider import BoxCollider
        root.collider=BoxCollider(root,center=Vec3(0,0,0),size=Vec3(1,1,1))
    return root

from walk_probe import WalkProbe
class GroundedController(FirstPersonController):
    def jump(self):
        if storm and storm.t is None and not (pause_panel.enabled or options.enabled or stations.panel.enabled or letter_panel.enabled):
            storm.leap.begin()
    def update(self):
        if letter_panel.enabled or stations.panel.enabled:
            return
        if phase=='fire_exit' and aftermath and aftermath.collapse.breaker.stunned:return
        old_x,old_z=self.x,self.z
        if not hasattr(self,'probes'):self.probes=WalkProbe()
        self.probes.step(self)
        self.walked=getattr(self,'walked',0)+math.hypot(self.x-old_x,self.z-old_z)
        if settings['footsteps']!='on': self.walked=0
        elif self.walked>.73 and self.grounded:
            self.walked=0
            sound('step'+str(random.randrange(1,5)))
        # Small, continuous camera movement; collision remains on the controller.
        walking=any(held_keys[k] for k in ('w','a','s','d')) and self.grounded
        self._step_clock=getattr(self,'_step_clock',0)+min(time.dt,.05)*(7 if walking else 1.6)
        target=1.78+(.012 if walking else .004)*math.sin(self._step_clock)
        self.camera_pivot.y=lerp(self.camera_pivot.y,target,min(1,time.dt*10))


scene.set_shader_input('mist_color',Vec4(.06,.06,.06,0))
scene.set_shader_input('mist_range',Vec2(4,19))
world=Entity(); player=GroundedController(position=(-4,1,-3),height=1.78,speed=1.75,gravity=1); player.cursor.color=color.light_gray
hud=Text(parent=camera.ui,position=(-.84,.44),scale=1.2); hint=Text(parent=camera.ui,origin=(0,0),y=-.38,scale=1.1); clock=Text(parent=camera.ui,origin=(0,0),y=.32,scale=3); shade=Entity(parent=camera.ui,model='quad',scale=(4,1),color=color.rgba32(0,0,0,0),z=-.2); credits=Text(parent=camera.ui,origin=(0,0),scale=2,z=-.32,enabled=False)
phase='wake'; elapsed=0; water=0; freeze=0; carrying=False; seal=None; portal=None; water_obj=None; family=[]; target=None; dark=0; alarm=None; noise=None; bath_sound=None

HOME_SCALE = .60
night=True
def home_pos(pos):
    x,y,z=pos
    return Vec3(x*HOME_SCALE,y,z*HOME_SCALE) if night else Vec3(x,y,z)

def dim(tint):
    return tuple(int(v*.91) for v in tint) if night else tint

def block(pos,scale,tint=(65,65,65),tex=None):
    e=Prop(parent=world,model='cube',position=pos,scale=scale,color=color.rgb32(*dim(tint)),collider='box')
    e.shader = world_shader
    if tex:
        apply_tex(e,tex)
        # Repeat at room scale rather than stretching one patch over an entire wall.
        a,b=sorted((abs(scale[0]),abs(scale[1]),abs(scale[2])),reverse=True)[:2]
        e.set_shader_input('texture_scale',Vec2(max(1,a/1.6),max(1,b/1.6)))
    return e
@lru_cache(None)
def baked_colors(name,index):
    vertices=geometry(name)[index][0]
    colors=[]
    for j in range(0,len(vertices),3):
        a,b,c=(Vec3(*v) for v in vertices[j:j+3])
        normal=(b-a).cross(c-a)
        n=normal.normalized() if normal.length()>0.000001 else Vec3(0,1,0)
        f=.78+.22*abs(n.dot(Vec3(.25,.91,.32)))
        colors.extend([color.rgb32(int(f*255),int(f*255),int(f*255))]*3)
    return colors

def model(name,pos,scale=1,rot=0,tint=(150,150,150)):
    root=Prop(parent=world,position=pos,scale=scale,rotation_y=rot)
    for index,(vertices,uvs,mat) in enumerate(geometry(name)):
        rgb=mat.get('rgb',(1,1,1))
        colors=baked_colors(name,index)
        e=Prop(parent=root,model=Mesh(vertices=vertices,uvs=uvs,colors=colors,mode='triangle'),color=color.rgb32(*(int(max(0,min(255,dim(tint)[i]*rgb[i]))) for i in range(3))),double_sided=True)
        e.shader = world_shader
        if 'tex' in mat and not name.endswith('Cute-Seal.obj'):
            texture=mat['tex']
            upgraded={'wood.png':'wood_liminal.png','cloth.png':'cloth_liminal.png','white.png':'enamel_033.png'}
            if name.startswith(P) and Path(texture).name in upgraded: texture=P+upgraded[Path(texture).name]
            apply_tex(e,texture)
        if name.endswith(('blanket.obj','pillow.obj','sofa.obj')): surface(e,'cloth')
        if name.endswith('Cute-Seal.obj'):
            g=int(sum(rgb)/3*dim(tint)[0]); e.color=color.rgb32(g,g,g)
    return root

# Persistent presentation settings, shared by both seal variants.
settings_path = launch_root/'settings.json'
settings = load_settings(ROOT/'_test_defaults_.json' if SMOKE and '--nexus-test' not in sys.argv else settings_path)
configure(settings['language'])
lighting=Lighting(globals())
scene.set_shader_input('occlusion',texload('assets/surfaces/shadow.png'))
scene.set_shader_input('burn_age',0.)
scene.set_shader_input('ruins',0.)
scene.set_shader_input('fold',0.)
ruined=False
collapse=False
scene.set_shader_input('scorch',0.)
scene.set_shader_input('print_light',0.)
refresh_maps()

def make_seal(pos,tint):
    root=Prop(parent=world,position=pos)
    if settings['seal']=='original':
        visual=model(S+'Cute-Seal.obj',(0,0,0),1,0,tint); visual.parent=root; visual.position=(0,0,0)
    else:
        visual=Prop(parent=root)
        body=model(L+'seal_body.obj',(0,0,0),1,0,tint); body.parent=visual
        root.fins=[]; root.tails=[]
        for side in (-1,1):
            fin=model(L+'seal_flipper.obj',(side*.16,.11,-.10),1,side*65,tint); fin.parent=visual
            root.fins.append((fin,side))
            tail=model(L+'seal_tail.obj',(side*.04,.085,.43),1,side*24,tint); tail.parent=visual
            root.tails.append((tail,side))
    root.visual=visual;root.variant=settings['seal']
    if night: root.scale=(.85/HOME_SCALE,.85,.85/HOME_SCALE)
    return root

def animate_seal(dt):
    if not seal or not seal.enabled: return
    v=seal.visual; t=elapsed
    moving = phase == 'follow' and not ice_encounter.seal_paused
    petting = phase in ('pet', 'repick')
    v.y=(.025 if moving else .009)*math.sin(t*(8 if moving else 2.5))
    v.scale=(1+.018*math.sin(t*3),1+.035*math.sin(t*3),1-.012*math.sin(t*3))
    v.rotation_x=(5 if moving else 2)*math.sin(t*(8 if moving else 2))
    v.rotation_z=(7 if petting else 2)*math.sin(t*3)
    v.rotation_y=(5 if carrying else 2)*math.sin(t*2)
    for fin,side in getattr(seal,'fins',[]):
        fin.rotation_y=side*(65+(18 if moving else 5)*math.sin(t*(8 if moving else 2.4)))
        fin.rotation_x=(13 if moving else 3)*math.sin(t*6+side)
    for tail,side in getattr(seal,'tails',[]):
        tail.rotation_x=(10 if moving else 4)*math.sin(t*5+side)


def prop(name,pos,scale=1,rot=0):return model(P+name+'.obj',pos,scale,rot)
from weather import Weather
particle_mode=None
airborne=None
weather=None
def start_particles(mode):
    global weather,particle_mode
    particle_mode=mode
    weather=Weather(world,mode)
def update_particles(dt):
    if weather:weather.update(player,settings['effects'])

ice_encounter = None
apartment_details = None
aftermath = None


storm=None
def clear():
    global polar_ocean,storm
    if storm:destroy(storm.icon);storm=None;player.camera_pivot.y=1.78
    polar_ocean=None
    bathroom.detach()
    global particle_mode, ice_encounter, alarm, noise, bath_sound, wind, apartment_details
    apartment_details = None
    for audio in audio_instances[:]:
        stop_sound(audio)
    alarm = noise = bath_sound = wind = None
    letter_panel.enabled = False
    ice_encounter = None
    global weather,airborne
    airborne=None
    weather=None; particle_mode=None
    horror.clear()
    global world,seal,portal,water_obj,family,carrying
    if seal and carrying: dispose_tree(seal)
    dispose_tree(world); lighting.pool.clear()
    world=Prop(); seal=portal=water_obj=None; family=[]; carrying=False

def teleport(pos):
    player.position=home_pos(pos); player.rotation_y=0; player.camera_pivot.rotation_x=0; player.air_time=0; player.grounded=False
    if night: remember_safe()

# Apartment layout: bedroom -> passage -> kitchen -> hall -> bathroom / exit.
BED_SPAWN=(-8.8,1,4.7)
knife=None; bedside_clock=None; letter=None; wind=None; anomaly=-1; bedroom_door=None; bedroom_door_open=False; door_leaf=None
FIRST_LETTER = 'Behind the windows\nthere is nothing left.'
SECOND_LETTER = 'You brought it home.\nNow let it go.'
letter_panel = Entity(parent=camera.ui, z=-.35, enabled=False)
Entity(parent=letter_panel, model='quad', scale=(5, 2), color=color.rgba32(5, 7, 9, 215), z=.05)
paper_card=Entity(parent=letter_panel, model='quad', scale=(.72,.514),z=.02)
apply_tex(paper_card,'assets/paper.jpg')
letter_text = Text(parent=letter_panel, text=FIRST_LETTER, origin=(0, 0), scale=1.36, color=color.rgb32(54,40,30))
Text(parent=letter_panel, text='E / T / J / ESC   Close', origin=(0, 0), y=-.213,scale=.82,color=color.rgb32(100,64,47))
BEDROOM_DOOR_POS = (-5, 0, 4)
BATH_POS=(9.97,0,-4.05)
MIRROR_ACTION = ('Inspect the mirror', (8.25, 0, -2.65), 2)
BATH_FULL = 100
BATH_WATER_LOW = .157
BATH_WATER_HIGH = .55
BATH_FILL_SECONDS = 7
ICE_SEAL_SPEED = 1.65
DOOR_POS=(5,0,-7.8)
PORTAL_POS=(BATH_POS[0],.584,BATH_POS[2])


@lru_cache(None)
def furniture_geometry():
    ring=[(-.42,-.5),(.42,-.5),(.5,-.42),(.5,.42),(.42,.5),(-.42,.5),(-.5,.42),(-.5,-.42)]
    v=[]; uv=[]; cs=[]
    def tri(a,b,c,k):
        v.extend((a,b,c)); uv.extend(((0,0),(1,0),(1,1))); cs.extend([color.rgb32(int(k*255),int(k*255),int(k*255))]*3)
    for i in range(8):
        a,b=ring[i],ring[(i+1)%8]; q=(a[0],-.5,a[1]); w=(b[0],-.5,b[1]); e=(b[0],.5,b[1]); t=(a[0],.5,a[1]); k=.72+.22*abs(math.sin(i*math.pi/4))
        tri(q,w,e,k); tri(q,e,t,k); tri((0,.5,0),t,e,1); tri((0,-.5,0),w,q,.6)
    return v,uv,cs

def furniture_mesh():
    v,uv,cs=furniture_geometry()
    return Mesh(vertices=v,uvs=uv,colors=cs,mode='triangle')

def ice_rock(pos,size,seed):
    rng=random.Random(seed); v=[]; cs=[]; n=7
    rings=[]
    for y,radius in [(0,1),(.48,.72),(1,.13)]:
        rings.append([(math.cos(i*math.tau/n)*radius*rng.uniform(.8,1.2),y+rng.uniform(-.05,.05),math.sin(i*math.tau/n)*radius*rng.uniform(.8,1.2)) for i in range(n)])
    for j in range(2):
        for i in range(n):
            a,b=rings[j][i],rings[j][(i+1)%n]; c,d=rings[j+1][(i+1)%n],rings[j+1][i]; v.extend((a,b,c,a,c,d)); k=rng.randint(85,155); cs.extend([color.rgb32(k,k+12,k+23)]*6)
    for i in range(n):
        v.extend((rings[2][i],rings[2][(i+1)%n],(0,1.04,0))); cs.extend([color.rgb32(150,170,185)]*3)
    return Prop(parent=world,model=Mesh(vertices=v,colors=cs,mode='triangle'),position=pos,scale=size,shader=world_shader,double_sided=True)

def curtain_pair(x,z,width):
    verts=[];colors=[];uvs=[]
    for side in (-1,1):
        for i in range(32):
            for j in range(6):
                for a,b in ((0,0),(1,0),(1,1),(0,0),(1,1),(0,1)):
                    u=(i+a)/32;v=(j+b)/6
                    wave=math.sin(25*u+.36*v+.22*side)
                    flare=.08*v*v+.026*math.sin(4*v)
                    verts.append((x+side*(width*.5+.11-u*(.45+flare)),2.49-1.13*v+.021*wave*v,
                                  z-.195-.061*wave-.043*v*v))
                    lit=int(129+31*wave-28*v)
                    colors.append(color.rgb32(lit,lit+5,lit+7));uvs.append((u,v))
    cloth=Prop(parent=world,model=Mesh(vertices=verts,uvs=uvs,colors=colors),shader=world_shader,double_sided=True)
    surface(cloth,'cloth')

def furnish():
    global knife,bedside_clock,letter,tv_set
    # Low-poly furniture, kept against walls to leave the route open.
    wood=(82,82,82); metal=(168,170,172); ceramic=(155,155,155)
    def part(pos,size,tint=wood,solid=False):
        e=Prop(parent=world,model=furniture_mesh(),position=pos,scale=size,color=color.rgb32(*dim(tint)),shader=world_shader,double_sided=True)
        if tint==wood:
            e.color=color.rgb32(174,160,145);surface(e,'oak')
        elif tint==metal:surface(e,'steel')
        if solid: e.collider='box'
        return e
    def table(x,z,w,d,h=.75):
        handmade('table_squareform',(x,h/2,z),(w,h,d),solid=True)
    def chair(x,z):
        table(x,z,.48,.48,.43); part((x,.75,z+.19),(.48,.65,.09),wood)
    def window(x,z,w=1.7):
        # Inset-looking dark night glazing, no exterior light.
        part((x,2,z),(w,1.1,.035),(0,0,0))
        for dx in (-w/2,0,w/2): part((x+dx,2,z-.025),(.055,1.16,.05),metal)
        for dy in (-.55,0,.55): part((x,2+dy,z-.025),(w,.055,.05),metal)
        part((x,1.42,z-.09),(w+.15,.08,.23),wood)
    window(-7,6.88); window(0,7.88,2); window(7,7.88,1.4)
    # Bedroom: wardrobe, bedside cabinet and elevated old CRT TV.
    part((-6.53,.46,1.59),(2.42,.92,.79),wood,True)
    part((-6.53,.46,2),(.035,.84,.025),(40,40,40))
    for x,tilt in [(-10.0,-5),(-7.5,5)]:
        cabinet=part((x,.32,6.0),(.65,.64,.65),wood,True); cabinet.rotation_z=tilt
    part((-10,.73,6),(.34,.18,.22),(55,55,55))
    bedside_clock=Text(parent=world,text='2:17',position=(-10,.75,5.875),scale=3,color=color.rgb32(125,125,125),origin=(0,0),double_sided=True)
    lamp=model(L+'lamp.obj',(-7.5,.66,6),1,0,(125,125,125)); lamp.rotation_z=12
    part((-10,.32,2.08),(.85,.64,.77),wood,True)
    appliances(globals())
    from ember import letter_table
    letter=letter_table(globals())
    sofa=model(L+'sofa.obj',(1.4,0,6.9),1,0,(150,150,150))
    from ursina.collider import BoxCollider
    sofa.collider=BoxCollider(sofa,center=Vec3(0,.45,0),size=Vec3(2.1,.9,.85))
    table(3.4,4.6,1.5,.85,.75)
    chair(3.4,5.45)
    knife=Prop(parent=world,position=(6.3,.78,4.5),rotation_y=-90)
    global blade, glint
    blade=model(L+'knife_blade.obj',(0,0,0),1,0,(255,255,255)); blade.parent=knife
    knife.scale = 1.7
    for face in blade.children:
        vertices = face.model.vertices
        normals = []
        for index in range(0, len(vertices), 3):
            a, b, d = (Vec3(*v) for v in vertices[index:index+3])
            normal = (b-a).cross(d-a)
            normal = normal.normalized() if normal.length() > .000001 else Vec3(0,1,0)
            normals.extend([normal] * 3)
        face.model.normals = normals
        face.model.generate()
        face.shader = knife_shader
        face.color = color.white
    glint=Prop(parent=knife, position=(0,.035,.14), enabled=False)
    for tilt in (0, 90, 45, -45):
        Prop(parent=glint, model='quad', scale=(.025, .43), rotation_z=tilt,
               color=color.white, billboard=True, shader=unlit_shader, double_sided=True)
    Prop(parent=knife,model=furniture_mesh(),position=(0,0,-.09),scale=(.07,.045,.18),color=color.rgb32(35,35,35),shader=world_shader)
    # Kitchen worktops along east wall and dining nook.
    table(6.3,4.5,1.25,.75); chair(6.3,5.35)
    part((8.35,.48,2.2),(.85,.96,.85),metal,True)
    for dx in (-.2,.2):
        for dz in (-.2,.2): part((8.35+dx,.98,2.2+dz),(.23,.025,.23),(35,35,35))
    part((8.35,.48,3.3),(.85,.96,.85),wood,True)
    part((8.35,.98,3.3),(.65,.05,.52),metal)
    part((8.65,1.12,3.3),(.08,.25,.08),metal)
    # Bathroom fixtures at the far wall, away from doorway and bath.
    model(L+'toilet.obj',(-.23,0,-2.76),1,-90,(185,185,185))
    model(L+'sink.obj',(-.37,0,-5.12),1,-90,(190,202,210))
    part((-.84,1.69,-5.12),(.06,.96,1.16),metal)
    part((-.798,1.69,-5.12),(.022,.87,1.06),(109,156,172))
    part((7.55,.43,-5.45),(.65,.86,.65),metal,True)
    part((7.55,.45,-5.10),(.42,.42,.04),(45,45,45))
    model(L+'sink.obj',(8.25,0,-2.65),1.13,0,(185,185,185))

    # Entrance coat hooks and mat.
    part((3.15,1.75,-6.1),(.12,.25,1.1),wood)
    for z in (-6.45,-6.1,-5.75): part((3.29,1.75,z),(.22,.07,.07),metal)
    part((5,.015,-7.15),(1.3,.025,.65),(42,42,42))

    # Small props, all grayscale, with hand-built flat polygon silhouettes.
    def roundprop(pos, size, tint, sides=8, top=True):
        vs=[]; cs=[]
        for i in range(sides):
            a=i*math.tau/sides; b=(i+1)*math.tau/sides
            u=(math.cos(a)*.5,-.5,math.sin(a)*.5); v=(math.cos(b)*.5,-.5,math.sin(b)*.5)
            w=(v[0],.5,v[2]); q=(u[0],.5,u[2])
            vs.extend((u,v,w,u,w,q)); c=color.rgb32(*dim(tuple(int(x*(.65+.35*abs(math.cos(a)))) for x in tint))); cs.extend([c]*6)
            if top: vs.extend(((0,.5,0),q,w)); cs.extend([color.rgb32(*dim(tint))]*3)
        return Prop(parent=world,model=Mesh(vertices=vs,colors=cs,mode='triangle'),position=pos,scale=size,shader=world_shader,double_sided=True)
    # Curtains, wall trim, framed pictures and radiator.
    for x,z,w in [] if ruined else [(-7,6.88,1.7),(0,7.88,2),(7,7.88,1.4)]:
        part((x,2.47,z-.15),(w+.35,.045,.045),metal)
        curtain_pair(x,z,w)
        for j in range(9): part((x+(j-4)*.13,.64,z-.16),(.10,.58,.18),(100,100,100))
    # Kitchen crockery, kettle, handles and tiled backsplash.
    for z in (2.2,3.3):
        part((7.90,.72,z),(.04,.06,.40),(35,35,35))
        for j in range(4): part((8.87,1.24+j*.18,z),(.035,.16,.80),(91+j*4,)*3)
    model(L+'kettle.obj',(8.35,1.00,2.2),1,0,(155,155,155))
    model(L+'plate.obj',(4.6,.012,3.8),1,0,(200,200,200))
    model(L+'cup.obj',(3.7,.76,4.5),1,0,(185,185,185))
    model(L+'plate.obj',(4.1,.013,4.1),.95,0,(175,175,175))
    global pillow
    pillow=model(L+'pillow.obj',(-10.24,.82,4),1,-90,(190,190,190))
    model(L+'blanket.obj',(-9.28,.77,4),1,-90,(130,130,130))
    part((3.9,.04,5.8),(.18,.035,.24),(80,80,80)).rotation_y=38
    # Bathroom supplies and low-poly washer door.
    for i in range(3): roundprop((8.17+i*.13,1.22,-2.65),(.09,.18+i*.035,.09),(130-i*18,)*3)
    for i in range(10):
        a=i*math.tau/10; q=part((7.55+math.cos(a)*.23,.45+math.sin(a)*.23,-5.07),(.12,.055,.045),metal); q.rotation_z=math.degrees(a)+90
    part((10.75,1.48,-4.9),(.07,.08,.65),metal); part((10.65,1.19,-4.9),(.09,.54,.48),(92,92,92))
    # Shoes and coat silhouette by entrance, no extra collision obstacles.
    for z in (-6.45,-6.12): part((3.45,.09,z),(.43,.18,.23),(39,39,39))
    part((3.30,1.34,-6.1),(.20,.78,.54),(48,48,48))

def cylinder_mesh(sides=12):
    vertices=[]
    for i in range(sides):
        a=math.tau*i/sides; b=math.tau*(i+1)/sides
        u=(.5*math.cos(a),-.5,.5*math.sin(a))
        v=(.5*math.cos(b),-.5,.5*math.sin(b))
        q=(u[0],.5,u[2]); w=(v[0],.5,v[2])
        vertices.extend((u,q,w,u,w,v,(0,.5,0),w,q,(0,-.5,0),u,v))
    return Mesh(vertices=vertices,mode='triangle')

def handmade_details():
    def piece(pos,size,gray,model='cube',rot=0):
        custom=model=='cylinder'
        return Prop(parent=world,model=cylinder_mesh() if custom else model,position=pos,scale=size,color=color.rgb32(*dim((gray,)*3)),rotation_y=rot,shader=world_shader,double_sided=custom)
    # Thirty individually placed details; no new route obstacles.
    specs=[
      ((-10.42,.65,4),(.65,.16,.36),135,'sphere',0), # pillow
      ((-9.32,.53,4),(1.1,.07,1.15),85,'cube',0), # blanket
      ((-10,.69,6.22),(.13,.04,.18),95,'cube',12), # bedside book
      ((-10.03,.78,6.1),(.12,.025,.06),150,'cube',0), # clock buttons
      ((-7.5,.68,6),(.22,.04,.22),80,'cylinder',0), # lamp foot
      ((-7.3,.68,6.15),(.018,.018,.28),35,'cube',20), # lamp wire
      ((-6.34,.6,2.02),(.04,.22,.04),130,'cube',0), # wardrobe handle
      ((-6.72,.6,2.02),(.04,.22,.04),130,'cube',0), # second handle
      ((-.9,1.58,.65),(1.1,.07,.75),90,'cube',0), # TV shelf
      ((-.9,1.3,.33),(.025,.55,.025),35,'cube',0), # TV cable
      ((1.0,.74,6.9),(.35,.14,.36),130,'sphere',25), # throw cushion
      ((1.8,.73,6.9),(.30,.14,.32),105,'sphere',-15), # second cushion
      ((3.1,.76,4.6),(.12,.025,.18),115,'cube',20), # coaster
      ((3.7,.82,4.5),(.10,.12,.10),115,'cylinder',0), # cup
      ((3.9,.02,4.2),(.18,.025,.18),145,'cylinder',0), # fallen saucer
      ((7.59,1.15,.63),(.045,.24,.045),145,'cube',0), # fridge handle
      ((7.59,1.35,.92),(.01,.18,.13),155,'cube',0), # fridge note
      ((8.35,1.02,2.2),(.24,.04,.24),70,'cylinder',0), # burner ring
      ((8.0,.88,2.0),(.06,.06,.06),125,'sphere',0), # stove knob
      ((8.0,.88,2.3),(.06,.06,.06),125,'sphere',0), # second knob
      ((8.35,1.03,3.3),(.22,.025,.20),45,'cube',0), # sink basin
      ((8.62,1.20,3.3),(.20,.04,.05),145,'cube',0), # faucet spout
      ((-.23,.59,-2.76),(.42,.07,.49),155,'sphere',0), # toilet seat
      ((-.56,.98,-2.76),(.12,.04,.07),140,'cube',0), # flush button
      ((8.25,1.09,-2.65),(.35,.03,.32),65,'sphere',0), # basin inset
      ((8.25,1.23,-2.83),(.05,.24,.05),150,'cylinder',0), # basin tap
      ((8.25,1.75,-2.10),(.68,.84,.025),110,'cube',0), # mirror backing
      ((8.25,1.75,-2.125),(.58,.74,.012),75,'cube',0), # mirror face
      ((5.35,1.12,-7.65),(.06,.18,.05),140,'cube',0), # door latch
      ((5,.04,-7.0),(.65,.02,.35),72,'cube',0), # mat inset
    ]
    for i,(pos,size,gray,shape,rot) in enumerate(specs):
        if i in {0,1,4,8,9,15,16,10,11,13,14,17,18,19,20,22,23,24,25,26,27,29}: continue
        piece(pos,size,gray,shape,rot)

def bath_water_mesh():
    # The OBJ tub has a diagonal basin with straight inner walls.
    # These dimensions are in the tub's normalized model coordinates.
    half_length, half_width, bevel = 1.032, .544, .035
    rim = (
        (-half_length + bevel, -half_width),
        (-half_length, -half_width + bevel),
        (-half_length, half_width - bevel),
        (-half_length + bevel, half_width),
        (half_length - bevel, half_width),
        (half_length, half_width - bevel),
        (half_length, -half_width + bevel),
        (half_length - bevel, -half_width),
    )
    angle = math.atan2(-.6396, .7687)
    along_x, along_z = math.cos(angle), math.sin(angle)
    vertices = [(0, 0, 0)]
    vertices.extend((u * along_x - v * along_z, 0, u * along_z + v * along_x)
                    for u, v in rim)
    triangles = [(0, (i + 1) % len(rim) + 1, i + 1) for i in range(len(rim))]
    return Mesh(vertices=vertices, triangles=triangles)


def apartment():
    global seal,water_obj,water,night,bedroom_door,bedroom_door_open,door_leaf,anomaly,wind,apartment_details
    scene.set_shader_input('mist_color',Vec4(.06,.06,.06,.18)); scene.set_shader_input('mist_range',Vec2(3,13))
    night=True; scene.fog_density=0; window.color=color.black; clear(); world.scale=(HOME_SCALE,1,HOME_SCALE); water=0; anomaly=-1; letter_panel.enabled=False
    wind=sound("wind",True) if not menu.enabled else None
    global ceilings
    ceilings=[]
    def room(x0,x1,z0,z1):
        x=(x0+x1)/2; z=(z0+z1)/2
        block((x,-.15,z),(x1-x0,.3,z1-z0),(174,169,165),'assets/surfaces/tile_512.jpg' if x0 in (7,-1) else P+'floor_liminal.png')
        ceilings.append(block((x,2.60,z),(x1-x0+.22,.2,z1-z0+.22),(111,107,102)))
    def wx(x,z0,z1):
        block((x,1.30,(z0+z1)/2),(.2,2.6,z1-z0+.2),(151,157,161),P+'wall_liminal.png')
    def wz(z,x0,x1):
        block(((x0+x1)/2,1.30,z),(x1-x0+.2,2.6,.2),(151,157,161),P+'wall_liminal.png')
    room(-11,-5,1,7); room(-5,-2,3,5); room(-2,9,0,8)
    room(3,7,-8,0); room(7,11,-6,-2); room(-1,3,-6,-2)
    # Continuous lintels above every intentional doorway.
    for x,z,w,axis in [(-5,4,2,0),(-2,4,2,0),(7,-4,2,0),(5,0,4,1)]:
        block((x,2.45,z),(w,.30,.2) if axis else (.2,.30,w),(151,157,161),P+'wall_liminal.png')
    # Bedroom and connecting passage, with open doorways.
    wx(-11,1,7); wz(1,-11,-5); wz(7,-11,-5)
    wx(-5,1,3); wx(-5,5,7); wz(3,-5,-2); wz(5,-5,-2)
    # Kitchen, with openings toward bedroom and entrance hall.
    wx(-2,0,3); wx(-2,5,8); wx(9,0,8); wz(8,-2,9)
    wz(0,-2,3); wz(0,7,9)
    # Hall and bathroom, connected through a two-unit opening.
    wx(3,-8,-5); wx(3,-3,0); wx(-1,-6,-2); wz(-2,-1,3); wz(-6,-1,3)
    block((3,2.45,-4),(.2,.30,2),(151,157,161),P+'wall_liminal.png')
    wx(7,-8,-5); wx(7,-3,0); wz(-8,3,7)
    wx(11,-6,-2); wz(-6,7,11); wz(-2,7,11)
    model(L+'bed_frame.obj',(-9.62,0,4),1,-90,(160,160,160));  prop('kitchen_cabinets',(8.1,0,5.5),1,90)
    prop('door', DOOR_POS)
    tub = model(B + 'bath.obj', BATH_POS, 1, 50.24, (125, 125, 125))
    water_obj = Prop(parent=tub, model=bath_water_mesh(), y=BATH_WATER_LOW,
                       double_sided=True,color=color.rgba32(54, 133, 156, 205),
                       shader=bath_water_shader, enabled=False)
    furnish(); handmade_details(); horror_home()
    bedroom_door_open=False
    bedroom_door=Prop(parent=world,position=(-5,0,3.17))
    door_leaf=Prop(parent=bedroom_door,model='cube',position=(0,1.13,.83),scale=(.115,2.26,1.66),color=color.rgb32(75,75,75),collider='box',shader=world_shader)
    apply_tex(door_leaf,P+'wood_liminal.png')
    for side in (-1,1):
        Prop(parent=bedroom_door,model='cube',position=(side*.08,1.04,1.48),scale=(.12,.045,.15),color=color.rgb32(100,100,100),shader=world_shader)
    seal=make_seal((6.2,0,2.3),(170,170,170)); teleport((-7.95,.05,3.92)); player.rotation_y=90; start_particles('dust')
    stations.decorate_home()
    apartment_details = ApartmentDetails(world)
    dress(globals())
    bathroom.attach()
    if not ruined:lighting.windows(world)
    lighting.update(0)
    if menu.enabled and 'desktop' in globals(): desktop.show()

def setphase(p):
    global phase,elapsed
    phase=p; elapsed=0

def pick():
    global carrying
    seal.parent=camera; seal.scale=.80; seal.position=(.45,-.45,1.25); seal.rotation=(0,0,0); carrying=True

def drop(pos):
    global carrying
    seal.parent=world; seal.scale=(.85/HOME_SCALE,.85,.85/HOME_SCALE) if night else 1; seal.position=pos; seal.rotation=(0,0,0); carrying=False

def ice():
    global seal,freeze,night,ice_encounter,wind
    announce(''); night=False; scene.set_shader_input('mist_color',Vec4(.15,.19,.23,1)); scene.set_shader_input('mist_range',Vec2(9,42))
    if wind: stop_sound(wind)
    global polar_ocean
    letter_panel.enabled=False; clear(); freeze=0
    from polar_ocean import Ocean
    teleport((0,1,-8))
    polar_ocean=Ocean(globals(),world)
    scene.fog_color=color.rgb32(150,181,202); scene.fog_density=(12,65)
    lighting.ice(world)
    ice_encounter = IceEncounter(world)
    for i in range(3):
        Prop(parent=world, model='cube', position=(-1.4+i*.42, .55, 15),
               scale=(.12, 1.1, .12), color=color.rgb32(97, 139, 149), shader=world_shader)
        Prop(parent=world, model='cube', position=(-1.4+i*.42, 1.1, 15),
               scale=(.22, .1, .22), color=color.rgb32(190, 209, 211), unlit=True)
    wind = sound('wind', True)
    sound('floe',True)
    seal=make_seal((0,0,-6),(190,190,190)); teleport((0,1,-8)); pick(); start_particles('snow'); setphase('ice_drop')
    global storm
    from storm import Storm
    storm=Storm(globals())

def street():
    global night, wind
    announce(''); night=False; scene.set_shader_input('mist_color',Vec4(.09,.09,.10,1)); scene.set_shader_input('mist_range',Vec2(10,36)); scene.fog_density=(10,55); window.color=color.rgb32(25,25,27)
    if wind: stop_sound(wind)
    letter_panel.enabled=False; clear()
    block((0,-.2,0),(30,.4,60),(105,105,105),P+'asphalt_033.png')
    for z in range(-26,29,4): block((0,.012,z),(.10,.012,1.6),(135,135,130))
    for side in (-1,1):
        block((side*5.5,.08,0),(2,.16,60),(130,130,130),P+'concrete_033.png')
        for z in range(-22,27,9):
            x=side*10
            block((x,1.6,z),(6,3.2,7),(105,105,103),P+'wall_liminal.png')
            roof=Mesh(vertices=[(-3,0,-3.6),(3,0,-3.6),(0,1.4,-3.6),(-3,0,3.6),(0,1.4,3.6),(3,0,3.6),(-3,0,-3.6),(0,1.4,-3.6),(0,1.4,3.6),(-3,0,-3.6),(0,1.4,3.6),(-3,0,3.6),(3,0,-3.6),(3,0,3.6),(0,1.4,3.6),(3,0,-3.6),(0,1.4,3.6),(0,1.4,-3.6)],mode='triangle')
            Prop(parent=world,model=roof,position=(x,3.2,z),color=color.rgb32(48,48,49),shader=world_shader,double_sided=True)
            face=side*6.97
            for dz in (-2,2):
                block((face,1.9,z+dz),(.06,1.05,1.3),(100,100,98))
                block((face-side*.04,1.9,z+dz),(.04,.88,1.12),(12,12,13))
            block((face,1.05,z),(.08,2.1,.85),(48,48,47))
    rng=random.Random(33)
    for i in range(13):
        Prop(parent=world,model='sphere',position=(4+rng.uniform(-.55,.55),rng.uniform(.35,.85),7+rng.uniform(-.65,.65)),scale=(.75,.85,.75),color=color.rgb32(35+rng.randrange(12),49+rng.randrange(15),38),shader=world_shader)
    wind = sound('wind', True)
    teleport((0,1,-6)); setphase('bush')

def near(pos,r=2.5):return distance_xz(player.position,home_pos(pos))<r*(HOME_SCALE if night else 1)

audio_instances = []
muted = False
mute_notice_until = 0.0
audio_gains = {'wind': .46, 'alarm': .90, 'water': .72, 'rustle': .75, 'ice_crack': .75, 'ear_ring': .16, 'fire_crackle': .5}
audio_gains.update({**{'step'+str(i):.35 for i in range(1,5)},'floe':.54,'latch':.59,'blaze':.7})
Audio.volume_multiplier = .85
def sound(name,loop=False):
    try:
        gain = audio_gains.get(name, .5)
        volume = 0 if muted else settings['volume'] * gain
        a = Audio(ROOT / 'assets/audio' / (name + '.wav'), loop=loop, autoplay=True, volume=volume)
        a.clip_key=name
        a.mix_gain = gain
        audio_instances.append(a)
        return a
    except Exception as exc:
        print('Audio unavailable:',name,exc)
        return None

def stop_sound(a):
    if a in audio_instances:
        audio_instances.remove(a)
        a.stop()

def apply_audio_mix():
    for a in audio_instances[:]:
        if not a.loop and not a.playing:
            stop_sound(a)
        elif a:
            gain=a.mix_gain
            if storm and a.loop:
                if storm.t is not None and storm.t>1.48:gain*=.16
                elif a is wind:
                    gain*=1.41+.42*math.sin(polar_ocean.time*.74)
                    a.balance=.36*math.sin(polar_ocean.time*.46)
            if a is noise and night and seal and not carrying:
                delta=seal.world_position-player.world_position
                gain*=max(.10,min(1.,3.5/(1+delta.length())))
                a.balance=clamp(delta.dot(player.right)/max(delta.length(),.01)*.45,-.45,.45)
            a.volume=0 if muted or pause_panel.enabled or options.enabled or stations.panel.enabled else settings['volume']*gain

def input(key):
    if storm and storm.t is not None:return
    global dark,portal,water,alarm,noise,muted,anomaly,bath_sound,bedroom_door_open,mute_notice_until
    if stations.panel.enabled:
        if key == 'escape':
            stations.close()
        return
    if options.enabled:
        if key=='escape': close_options()
        return
    if menu.enabled or pause_panel.enabled:
        if menu.enabled and key=='r' and morning.unlocked:
            morning.begin(True)
            return
        if menu.enabled: desktop.input(key)
        if key=="escape" and pause_panel.enabled: toggle_pause()
        return
    if letter_panel.enabled:
        if key in ('e', 't', 'j', 'escape'):
            letter_panel.enabled = False
            player.cursor.enabled = True
            story_update(0)
        return
    if key=='j' and phase=='landing' and morning.memory.pages:
        pages=morning.memory.pages
        letter_text.text='\n\n'.join(msg for i,msg in [
            (1,morning.tr('02    /    Сначала ноль, потом один.','02    /    Zero first, then one.')),
            (2,morning.tr('07    /    Последняя цифра — девять.','07    /    The last digit is nine.'))] if i in pages)
        letter_panel.enabled=True
        player.cursor.enabled=False
        return
    if key=='j' and not morning.active and not aftermath and player.enabled and 'letter' in visited:
        letter_text.text=SECOND_LETTER if 'second_letter' in visited else FIRST_LETTER
        letter_panel.enabled=True
        player.cursor.enabled=False
        return
    if key in ('e','t') and can_read_letter():
        letter.enabled=False
        sound('rustle')
        letter_text.text = SECOND_LETTER if 'return' in visited else FIRST_LETTER
        letter_panel.enabled = True
        player.cursor.enabled = False
        if phase == 'letter':
            visited.add('letter')
        elif phase == 'return_letter':
            visited.add('second_letter')
        return
    if phase=='end' and key=='r' and morning.unlocked:
        morning.begin(True)
        return
    if morning.active and key not in ('escape','m'):
        morning.input(key)
        return
    if key=='e' and phase not in ('wake', 'inspect') and night and bedroom_door and not bedroom_door_open and near(BEDROOM_DOOR_POS, 1.6):
        bedroom_door_open=True; door_leaf.collider=None; anomaly=-2; sound('latch'); return
    if key == 'm':
        muted = not muted
        apply_audio_mix()
        mute_notice.text = 'Sound muted' if muted else f"Sound volume {round(settings['volume'] * 100)}%"
        mute_notice_until = wall_clock.monotonic() + 2
        mute_notice.enabled = True
        return
    if key=='escape':
        if phase=='end': return_to_menu()
        else: toggle_pause()
        return
    if key=='space' and storm:
        player.jump();return
    if key != 'e':
        return
    action = nearby_action()
    if not action or action[0] != 'E':
        return
    if phase == 'fire_exit':
        if aftermath.collapse.breaker.stunned:return
        aftermath.leave_house()
        return
    if phase == 'seal_stars':
        morning.begin()
        return
    if phase.startswith('quest_'):
        stations.open()
        return
    if story_input():
        return
    if phase=='find':
        if noise:stop_sound(noise)
        pick(); dark=1; setphase('bath')
    elif phase=='bath':
        drop((BATH_POS[0], BATH_WATER_LOW, BATH_POS[2]))
        water_obj.enabled = True
        bath_sound = sound('water', True)
        setphase('quest_valves')
    elif phase=='pet':sound('rustle'); setphase('repick')
    elif phase=='repick':pick(); setphase('door')
    elif phase == 'door':
        from ember import whirlpool
        portal=whirlpool(globals())
        sound('water')
        announce('The chain rattles. Water churns in the bathtub.')
        setphase('quest_chain')
    elif phase=='portal':dark=1; ice()
    elif phase=='ice_drop':
        drop((4.55,-.72,-5));sound('water');setphase('follow')
    elif phase=='circle':
        setphase('quest_circle')
    elif phase=='broken':clock.text=''; street()
    elif phase=='bush':
        finish_game()


OBJECTIVES = {
    'letter': 'Find the letter by the cups.',
    'window': 'Look for the kitchen window.',
    'find': 'Follow the sound in the kitchen.',
    'bath': 'Carry the seal to the bathroom.',
    'fill': 'Inspect the mirror while the bath fills.',
    'mirror': 'Find the bathroom mirror.',
    'pet': 'Go back to the seal.',
    'repick': 'Take the seal with you.',
    'door': 'Go to the front door.',
    'portal': 'Return to the vortex in the bath.',
    'follow': 'Stay close to the seal.',
    'circle': 'Approach the circle in the ice.',
    'echo': 'Follow the sound back to the kitchen.',
    'return_letter': 'Return to the letter.',
    'broken': 'Go to the front door.',
    'street_wait': 'Find the bush.',
    'bush': 'Walk up to the bush.',
    'fire_exit': 'The apartment is burning. Get to the front door.',
}
# The same radius controls the prompt and the interaction.
ACTIONS = {
    'window': ('Look outside', (7, 0, 7.5), 2.2),
    'bath': ('Put the seal in the bath', BATH_POS, 1.7),
    'mirror': MIRROR_ACTION,
    'pet': ('Pet the seal', BATH_POS, 1.7),
    'repick': ('Pick up the seal', BATH_POS, 1.7),
    'door': ('Try the front door', DOOR_POS, 2),
    'portal': ('Enter the vortex', PORTAL_POS, 1.7),
    'circle': ('Call the circle', (0, 0, 29.4), 1.85),
    'echo': ('Investigate the sound', (6.2, 0, 2.3), 2),
    'broken': ('Go outside', DOOR_POS, 1.7),
    'street_wait': ('Listen by the bush', (4, 0, 7), 3),
    'bush': ('Approach the bush', (4, 0, 7), 3),
    'fire_exit': ('Get outside', DOOR_POS, 1.7),
}


def reachable(position, radius):
    if not near(position, radius):
        return False
    start = Vec3(player.x, 1.25, player.z)
    end = home_pos(position)
    end.y = start.y
    delta = end - start
    if delta.length() < .05:
        return True
    hit = raycast(start, delta.normalized(), distance=delta.length(),
                  traverse_target=world, ignore=[player,tv_set] if night and abs(position[0]+.9)<.01 and position[2]<1.6 else [player])
    return not hit.hit


def can_read_letter():
    return (phase in ('letter', 'return_letter') and night and letter is not None
            and reachable(letter.position, 2))


def nearby_action():
    if phase == 'seal_stars' and aftermath.age >= 10:
        return 'E', 'Close your eyes'
    if phase in ('fall_grass', 'seal_stars'):
        return None
    if phase.startswith('quest_'):
        return stations.prompt()
    if phase not in ('wake', 'inspect') and night and not bedroom_door_open and near(BEDROOM_DOOR_POS, 1.6):
        return 'E', 'Open the bedroom door'
    if phase == 'wake':
        return 'E', 'Silence the alarm'
    if phase == 'ice_drop':
        return 'E', 'Release the seal into the sea'
    if phase == 'find' and reachable(seal.position, 2.5):
        return 'E', 'Pick up the seal'
    interaction = ACTIONS.get(phase)
    if phase == 'fill' and 'mirror' not in visited:
        interaction = MIRROR_ACTION
    if interaction:
        label, position, radius = interaction
        if reachable(position, radius):
            return 'E', label
    if can_read_letter():
        return 'E', 'Read the letter'
    return None


def overlay(name,z):
    e=Entity(parent=camera.ui,model='quad',scale=(camera.aspect_ratio,1),z=z,shader=unlit_shader,color=color.rgba32(255,255,255,0))
    apply_tex(e,'assets/effects/'+name+'.png')
    return e
vignette=overlay('vignette',-.08)
frost=overlay('frost',-.09)
grain=overlay('grain',-.07)
# Soft optical haze, not a full-screen motion blur shader.
soft_haze=overlay('soft_haze_034',-.065)
lens_active=False
def init_lens():
    global lens_active
    try:
        from liminal_lens import make_lens,install_glow
        camera.shader=make_lens()
        install_glow(camera)
        lens_active=camera.filter_quad is not None
    except Exception as exc:
        print('Lens fallback:',exc)
        if camera.filter_manager:
            camera.filter_manager.cleanup()
            camera.filter_manager=None
        camera.filter_quad=None

def assign_text(widget, value):
    if source_text(widget) != value:
        widget.text = value


def update():
    global elapsed,water,dark,freeze,family,anomaly,bath_sound
    present()
    if mute_notice.enabled and wall_clock.monotonic() >= mute_notice_until:
        mute_notice.enabled = False
    dt=min(time.dt,.1)
    if not SMOKE and player.enabled and phase != 'end' and not app.win.getProperties().getForeground():
        if letter_panel.enabled:
            letter_panel.enabled = False
            story_update(0)
        if stations.panel.enabled:
            stations.close()
        toggle_pause()
    if menu.enabled:
        desktop.update(dt)
        return
    if phase=='end' or pause_panel.enabled or options.enabled or letter_panel.enabled or stations.panel.enabled:return
    elapsed+=dt
    lighting.update(dt)
    if airborne and airborne.enabled!=settings['effects']:airborne.enabled=settings['effects']
    if storm and storm.tick(dt):return
    if morning.active:
        morning.update(dt)
        return
    if aftermath and phase in ('fire_exit', 'fall_grass', 'seal_stars'):
        if int(elapsed*6)!=int((elapsed-dt)*6): apply_audio_mix()
        aftermath.update(dt)
        if morning.active:return
        if phase=='seal_stars' and aftermath.age>19:
            morning.begin()
            return
        assign_text(chapter, ('V   /   8:88   •   II' if aftermath.repeat else 'IV   /   THE LAST NIGHT     8:88') if phase=='fire_exit' else 'IV   /   THE LAST NIGHT')
        assign_text(hint, ('E - Close your eyes' if phase == 'seal_stars' and aftermath.age >= 10
                          else 'The apartment is burning. Get to the front door.' if phase == 'fire_exit' else ''))
        if phase=='fire_exit':
            if not bedroom_door_open: assign_text(hint,'[E]   Open the bedroom door' if near(BEDROOM_DOOR_POS,1.6) else 'Open the bedroom door')
            elif bedroom_door: bedroom_door.rotation_y=lerp(bedroom_door.rotation_y,-95,min(1,dt*8))
        else: assign_text(hud,'')
        notice_time_update(dt)
        return
    if int(elapsed*4)!=int((elapsed-dt)*4): apply_audio_mix()
    story_update(dt)
    update_particles(dt)
    animate_seal(dt)
    if night and bedroom_door_open and bedroom_door:
        bedroom_door.rotation_y=lerp(bedroom_door.rotation_y,-95,min(1,dt*8))
    if night and knife and anomaly==-2 and player.x>-1.8*HOME_SCALE:
        anomaly=0
    if not settings['effects'] and anomaly>=0:
        knife.position=(6.3,.78,4.5); knife.rotation=(0,-90,0)
        blade.scale=(1,1,1); blade.rotation=(0,0,0); blade.position=(0,0,0)
        glint.enabled=False; anomaly=-1
    if night and knife and anomaly>=0:
        anomaly+=dt*2
        glint.enabled=anomaly<.10
        if anomaly<.20:
            tick=min(39,int(anomaly*200)); rng=random.Random(217+tick)
            blade.scale=(rng.uniform(4,36),rng.uniform(.6,6),rng.uniform(6,64))
            knife.rotation=(rng.uniform(-180,180),rng.uniform(-180,180),rng.uniform(-180,180))
            knife.position=(6.3+rng.uniform(-1,1)-max(0,anomaly-.1)*35,.78+rng.uniform(-.3,.5),4.5+rng.uniform(-1,1))
        else:
            knife.position=(6.3,.78,4.5); knife.rotation=(0,-90,0)
            glint.enabled=False
            blade.scale=(1,1,1); blade.rotation=(0,0,0); blade.position=(0,0,0)
            dark=max(dark,.85); anomaly=-1
    update_horror(dt)
    if apartment_details:
        apartment_details.update(dt, water, water_obj.y)
    if night and blade:
        for face in blade.children: face.set_shader_input('shine_time',elapsed)
    cold=phase in ('ice_drop','follow','circle','quest_route','quest_circle')
    for effect in (vignette,frost,grain,soft_haze): effect.scale_x=camera.aspect_ratio
    vignette.color=color.rgba32(255,255,255,115 if night else 85)
    frost.color=color.rgba32(255,255,255,int(220*freeze) if cold else 0)
    grain.color=color.rgba32(255,255,255,10 if night else 7)
    if phase=='broken': bedside_clock.color=color.rgb32(150,150,150) if int(elapsed*5)%9==0 else color.white
    dark=max(0,dark-dt*.48); shade.color=color.rgba32(0,0,0,int(255*max(dark,freeze*.55 if phase in ('follow','ice_drop','circle') else 0)))
    action = nearby_action()
    hud_value = ''
    if action:
        key, label = action
        hint_value = f'[{key}]   {label}'
        hint.color = color.rgb32(214, 232, 236)
    else:
        if phase == 'fill' and 'mirror' in visited:
            hint_value = 'Stay with the seal.'
        else:
            station_key = stations.current_key()
            hint_value = STATIONS[station_key][3] if station_key else OBJECTIVES.get(phase, '')
        hint.color = color.light_gray
    hud.x=-camera.aspect_ratio/2+.045
    hud.y=.398
    chapter.x=-camera.aspect_ratio/2+.045
    assign_text(chapter, chapter_for(phase))
    if phase=='follow':
        from leads import guide
        hint_value=guide(player.x,player.z,settings['language']=='ru') or hint_value
    assign_text(hint, hint_value if settings['hints'] else '')
    grain.enabled=settings['effects']; vignette.enabled=settings['effects']
    soft_haze.enabled=settings['effects'] and settings['blur']
    soft_haze.color=color.rgba32(255,255,255,65 if cold else 32)
    if lens_active:
        camera.set_shader_input('blur_strength',(.45+freeze*.55 if cold else .42+dark*.55) if settings['effects'] and settings['blur'] else 0.)
        camera.set_shader_input('desaturate',.24 if night else .14)
        camera.set_shader_input('cold',freeze*.6 if cold else 0.)
    assign_text(subtitle, notice_text if notice_time > 0 else '')
    if phase == 'fill':
        water = min(BATH_FULL, elapsed * BATH_FULL / BATH_FILL_SECONDS)
        water_obj.y = lerp(BATH_WATER_LOW, BATH_WATER_HIGH, water / BATH_FULL)
        fade_in = clamp(elapsed / .4, 0, 1)
        fade_out = clamp((BATH_FILL_SECONDS - elapsed) / .9, 0, 1)
        water_obj.set_shader_input('fill_time', elapsed)
        water_obj.set_shader_input('ripple_amount', .18 + .82*fade_in*fade_out)
        seal.y = max(BATH_WATER_LOW, water_obj.y - .08)
        hud_value = f'Cold water: {int(water)}%'
        if water >= BATH_FULL:
            if bath_sound:
                stop_sound(bath_sound)
                bath_sound = None
            setphase('quest_mirror' if 'mirror' in visited else 'mirror')
            announce('The pipes fall quiet. A voice whispers: do not leave it alone.')
    if phase in ('mirror', 'pet','repick','door'):
        water_obj.set_shader_input('fill_time',lighting.time)
    if phase in ('mirror', 'pet'):
        hud_value = f'Cold water: {BATH_FULL}%'
    if phase == 'pet':
        seal.look_at_2d(player.world_position, 'y')
    if phase=='portal' and portal:portal.rotation_y+=dt*116
    if phase in ('ice_drop','follow','circle','quest_route','quest_circle'):
        freeze += dt / 240
        hud_value = f'Freezing: {min(100, int(freeze*100))}%'
        if freeze >= 1:
            dark = 1
            ice()
            announce('The cold sent you back. Stay close to the seal.')
            return
    assign_text(hud, hud_value)
    if cold and polar_ocean: polar_ocean.tick(dt)
    if cold and (abs(player.x)>35 or player.z<-11 or player.z>39): teleport((0,.1,max(-8,min(27,player.z))))
    if phase == 'follow' and seal.z >= 14 and 'route' not in stations.completed:
        setphase('quest_route')
        announce('The seal stops. The ice markers are pointing in different directions.')
    if phase=='follow':
        facing_offset = 180 if settings['seal'] == 'generated' else 0
        cracked = ice_encounter.advance(dt, seal, player, ICE_SEAL_SPEED,
                                       facing_offset, settings['effects'])
        if cracked:
            sound('ice_crack')
            announce('The ice cracks. Follow the seal around it.', 3)
        if seal.z>=34.15 and player.z>26.7:
            seal.z=34.2
            for i in range(6):
                a=i*math.tau/6; family.append(make_seal((math.sin(a)*2.63,-.75,34.2+math.cos(a)*2.63),(180,180,180))); family[-1].rotation_y=math.degrees(a)
            setphase('circle')
    if cold and not carrying:
        from leads import swim
        t=polar_ocean.time
        if family:swim(seal,.32*math.sin(t*.65),34.2+.26*math.cos(t*.65),t,180)
        else:swim(seal,seal.x,seal.z,t)
    if cold:polar_ocean.wake(seal if not carrying else None, bool(family))
    for i,animal in enumerate(family):
        a=i*math.tau/6+.22*math.sin(t*.42)
        radius=2.48+.21*math.sin(t*.91+i)
        swim(animal,math.sin(a)*radius,34.2+math.cos(a)*radius,t,math.degrees(a)+180)
        animal.visual.y=.007*math.sin(elapsed*1.8+i)
        animal.visual.rotation_x=1.2*math.sin(elapsed*2+i)
        for fin,side in getattr(animal,'fins',[]):
            fin.rotation_y=side*(65+9*math.sin(elapsed*3+i))
    if player.y<-3: teleport((0,.1,-8) if cold else (0,.1,-6) if not night else (-7.95,.1,3.92))
    if night and player.y>.55: player.y=.04; player.air_time=0
    if night and not inside_home(player.x,player.z): player.position=last_safe
    elif night: remember_safe()


# Independent environmental details and timed anomalies. No loud jumpscares.
horror={}
def horror_home():
    from interior import Batch
    trims=[Batch(world) for _ in range(3)]
    def obj(key,pos,size,gray=70,rot=0):
        if key is None:
            trims[0 if pos[0]<-2 else 1 if pos[2]>0 else 2].box(pos,size,dim((gray,)*3),yaw=rot)
            return
        e=Prop(parent=world,model='cube',position=pos,scale=size,rotation_y=rot,color=color.rgb32(*dim((gray,)*3)),shader=world_shader)
        if key: horror[key]=e
        return e
    rng=random.Random(190)
    # 1-5: skirting, ceiling trim, door frames, thresholds, cracked plaster.
    for x0,x1,z0,z1 in [(-11,-5,1,7),(-2,9,0,8),(7,11,-6,-2)]:
        for z in (z0+.12,z1-.12):
            for y in (.09,2.43): obj(None,((x0+x1)/2,y,z),(x1-x0,.07,.045),48)
    for x,z in [(-5,4),(-2,4),(7,-4)]:
        for dz in (-.96,.96):obj(None,(x,1.15,z+dz),(.25,2.3,.09),85)
        obj(None,(x,2.32,z),(.25,.09,2),85); obj(None,(x,.015,z),(.35,.025,1.8),75)
    for i in range(18):obj(None,(rng.uniform(-10.7,-5.3),rng.uniform(.4,2.8),6.88),(.018,rng.uniform(.05,.3),.012),35,rng.randrange(20))
    # 6-15: abandoned objects, switch, sockets, cable, loose drawer, picture.
    for i in range(5):obj(None,(2.6+i*.24,.025,3.5+rng.random()*.5),(.16,.025,.12),95,rng.randrange(360))
    obj('switch',(-4.88,1.35,2.7),(.035,.16,.12),110)
    obj(None,(-4.85,1.35,2.7),(.025,.06,.045),48)
    obj(None,(.3,.28,7.86),(.14,.12,.025),95)
    obj(None,(-.4,.28,7.85),(.012,.5,.012),30)
    obj('drawer',(-10.0,.35,5.63),(.54,.16,.13),80)
    obj('picture',(4.5,2,7.85),(.48,.6,.04),95).rotation_z=8
    obj('picture_insert',(4.5,2,7.82),(.35,.47,.025),25).rotation_z=8
    obj('paper',(3.1,.76,4.6),(.27,.012,.19),145,21)
    horror['cup']=model(L+'cup.obj',(3.25,.76,4.8),.9,0,(170,170,170))
    # 16-20: TV static, shadow, clock hand, window reflection, hanging thread.
    obj('shadow',(8.86,1.25,6.4),(.02,2.2,.48),8)
    obj('hand',(2.2,2.35,7.85),(.025,.22,.025),110)
    obj('reflection',(0,2,7.81),(.025,.8,.01),20)
    # 21-25: bath drip, door chain, crooked tile, floor scuffs, breathing haze.
    obj('drip',(9.94,1.05,-3.11),(.025,.045,.025),125)
    obj('chain',(5.35,1.6,-7.65),(.025,.27,.025),100)
    obj('tile',(8.87,1.4,3.3),(.04,.15,.15),105).rotation_x=12
    for i in range(22):obj(None,(rng.uniform(-1.7,8.7),.009,rng.uniform(.3,7.6)),(.025,.008,rng.uniform(.05,.24)),35,rng.randrange(360))

    # Additional low-poly props and ambient motions.
    for name,pos,size,shade in [
        ('vent',(-9,2.25,6.82),(.65,.28,.04),65),('radio',(3.15,.85,4.6),(.35,.18,.16),65),
        ('antenna',(3.25,1.12,4.6),(.015,.36,.015),110),('book',(3.1,.78,4.85),(.23,.045,.31),75),
        ('key',(3.4,.77,4.85),(.09,.018,.025),140),('bottle',(8.2,.15,-3.4),(.09,.28,.09),100),
        ('soap',(8.25,1.16,-2.43),(.14,.045,.09),145),('towel',(9.56,1.4,-2.25),(.49,.65,.06),85),
        ('mat',(5.1,.014,-6.8),(.8,.025,.45),55),('pipe',(9.56,1.25,-2.155),(.08,2.5,.08),85),
        ('socket',(-9, .35,6.83),(.16,.16,.03),100),('switch',(-5.15,1.4,5.2),(.035,.16,.10),105),
        ('frame',(1.2,1.7,7.83),(.45,.62,.04),60),('hook',(9.56,1.76,-2.22),(.53,.054,.14),115),
        ('curtain',(-7.65,2,6.75),(.38,1.25,.08),45),('pendant',(3.1,2.35,4.8),(.18,.15,.18),75)]:
        obj(name,pos,size,shade)
    for i in range(5): obj(None,(-9,2.15+i*.045,6.79),(.55,.018,.02),28)
    for i in range(4): obj(None,(3.03+i*.055,.86,4.51),(.018,.10,.015),25)
    for batch in trims:batch.build(globals())
    horror['time']=0.0
def update_horror(dt):
    if not night or not horror:return
    t=horror['time']+dt; horror['time']=t
    horror['tv'].color=color.rgb32(*([251 if 8<t%27<8.35 else 104 if 'radio' in stations.completed else 204]*3))
    horror['shadow'].enabled=not (player.x>5*HOME_SCALE and player.z>5*HOME_SCALE)
    horror['hand'].rotation_z=-t*3
    horror['reflection'].x=math.sin(t*.7)*.55
    horror['drip'].y=1.05-(t%2.4)*.32
    horror['chain'].rotation_z=math.sin(t*.65)*3
    horror['drawer'].z=5.63-(.10 if t>35 else 0)
    horror['picture'].rotation_z=(-20 if 'return' in visited else 8)+math.sin(t*.4)*2
    horror['cup'].rotation_z=math.sin(t*.6)*2
    horror['paper'].rotation_y=21+math.sin(t*.5)*2
    horror['antenna'].rotation_z=math.sin(t*.6)*7
    horror['towel'].rotation_x=math.sin(t*.8)*2
    horror['pendant'].rotation_z=math.sin(t*.5)*3
    horror['frame'].rotation_z=math.sin(t*.3)*2




# Chapter controller and interface. All timed events are driven by game time.
last_safe=Vec3(-7.95,.1,3.92)
notice_time=0
notice_text=''
visited=set()
def inside_home(x,z):
    x,z=x/HOME_SCALE,z/HOME_SCALE
    return any(a-.08<=x<=b+.08 and c-.08<=z<=d+.08 for a,b,c,d in [(-11,-5,1,7),(-5,-2,3,5),(-2,9,0,8),(3,7,-8,0),(7,11,-6,-2),(-1,3,-6,-2)])
def remember_safe():
    global last_safe
    last_safe=Vec3(player.position)
def announce(text,seconds=8):
    global notice_time,notice_text
    notice_text=text; notice_time=seconds

def notice_time_update(dt):
    global notice_time
    notice_time=max(0,notice_time-dt)
    assign_text(subtitle,notice_text if notice_time>0 else '')


def begin_aftermath():
    global aftermath,storm
    if storm:destroy(storm.icon);storm=None;player.camera_pivot.y=1.78
    aftermath=Aftermath(globals())


def chapter_for(p):
    if p in ('quest_power', 'quest_radio'): return 'I   /   THE ALARM'
    if p in ('quest_valves', 'quest_mirror', 'quest_chain'): return 'II   /   THE WATER'
    if p in ('quest_route', 'quest_circle'): return 'III   /   THE WHITE SILENCE'
    if p in ('wake','inspect','letter','window','find'): return 'I   /   THE ALARM'
    if p in ('bath','fill','mirror','pet','repick','door','portal'): return 'II   /   THE WATER'
    if p in ('ice_drop','follow','circle'): return 'III   /   THE WHITE SILENCE'
    if p=='end': return ''
    return 'IV   /   THE RETURN'

def story_input():
    global dark,noise,anomaly
    p=phase
    if p=='wake':
        clock.text = ''
        if alarm: stop_sound(alarm)
        setphase('letter'); announce('The alarm stopped. A letter waits by the cups.'); return True
    if p == 'window':
        dark = .65
        noise = sound('rustle', True)
        announce('Nothing outside. Three knocks, then a sound behind you.')
        setphase('find')
        return True
    if p in ('fill', 'mirror'):
        visited.add('mirror')
        dark = .8
        announce('For a moment, the mirror is empty.', 4)
        if p == 'mirror':
            setphase('quest_mirror')
        return True
    if p=='echo':
        announce('Something has changed. Compare your memories of the kitchen.'); setphase('quest_changes'); return True
    if p=='street_wait':
        announce('A reply circles the street. Find the strongest signal.'); setphase('quest_echoes'); return True
    return False

def story_update(dt):
    global notice_time,dark
    notice_time=max(0,notice_time-dt)
    if phase=='letter' and 'letter' in visited and not letter_panel.enabled:
        setphase('quest_radio'); announce('The television repeats three broken transmissions.    [J]')
    if phase=='broken' and 'return' not in visited:
        visited.add('return'); setphase('echo'); announce('The clock reads 8:88. You hear the same sound again.')
    if phase == 'return_letter' and 'second_letter' in visited and not letter_panel.enabled:
        setphase('quest_message')
    if phase=='bush' and 'street' not in visited:
        visited.add('street'); setphase('street_wait')

chapter=Text(parent=camera.ui,position=(-.47,.44),scale=.85,color=color.rgb32(145,145,145))
subtitle=Text(parent=camera.ui,origin=(0,0),y=-.28,scale=1.1,color=color.rgb32(180,180,180))
mute_notice = Text(parent=camera.ui, origin=(0, 0), y=.4, enabled=False)
menu=Entity(parent=camera.ui,enabled=True,z=-.3)
from desktop_menu import DesktopMenu
chapter.color=color.rgb32(175,239,236)
hud.color=color.rgb32(255,218,161)
subtitle.color=color.rgb32(245,242,232)
for item in (chapter,hud,hint,subtitle):
    item.z=-.153
hud.scale=.95
subtitle.scale=.97
plates=[Entity(parent=camera.ui,model='quad',z=-.126,color=color.rgba32(5,19,29,216),enabled=False) for _ in range(3)]
meter=Text(parent=camera.ui,origin=(.5,.5),position=(.81,.45,-.21),scale=.81,enabled=False)
life_track=Entity(parent=camera.ui,model='quad',scale=(.377,.009),z=-.131,color=color.rgb32(75,50,51),enabled=False)
life_bar=Entity(parent=life_track,model='quad',origin=(-.5,0),x=-.5,z=-.002,color=color.rgb32(255,151,69))
stats_start=wall_clock.perf_counter()
frame_count=0
active_cap=0
last_layout=None
from floe_ui import Floe
floe_ui=Floe(globals())
for plate in plates:
    apply_tex(plate,'assets/glacier.png')
    plate.color=color.white
hint.scale=.98
hint.y=-.405
subtitle.y=-.245

def present():
    global stats_start,frame_count,active_cap,last_layout
    now=wall_clock.perf_counter()
    paused=menu.enabled or pause_panel.enabled or options.enabled or phase=='end' or stations.panel.enabled or letter_panel.enabled
    floe_ui.tick(paused)
    limit=60 if paused else settings['fps']
    if limit!=active_cap:
        ClockObject.getGlobalClock().setFrameRate(limit)
        active_cap=limit
        frame_count=0;stats_start=now
    frame_count+=1
    meter.enabled=settings['stats'] and not options.enabled
    if now-stats_start>=1:
        ms=(now-stats_start)*1000/frame_count
        if meter.enabled:meter.text=f'{1000/ms:.1f} FPS    {ms:.1f} ms'
        stats_start=now;frame_count=0
    shape=(camera.aspect_ratio,menu.enabled,paused,phase,source_text(hint),source_text(subtitle),bool(source_text(hud)),bool(source_text(chapter)),settings['language'])
    if shape!=last_layout:
        last_layout=shape
        aspect=camera.aspect_ratio
        meter.x=aspect/2-.035
        chapter.x=hud.x=-aspect/2+.045
        fire=phase=='fire_exit'
        for text in (chapter,hud,hint,subtitle):text.enabled=not paused
        width=max(.32,chapter.width+.093,hud.width+.093)
        plates[0].position=(-aspect/2+.022+width*.5,.413 if source_text(hud) or fire else .44,-.126)
        plates[0].scale=(width,.133 if fire else .109 if source_text(hud) else .062)
        plates[0].enabled=not paused and bool(source_text(chapter) or source_text(hud))
        for panel,widget in zip(plates[1:],(hint,subtitle)):
            panel.enabled=not paused and bool(source_text(widget))
            if panel.enabled:
                panel.scale=(min(aspect-.02,widget.width+.068),.067)
                panel.position=(0,widget.y,-.126)
        life_track.enabled=not paused and fire
        life_track.position=(-aspect/2+.234,.365,-.131)
    if life_track.enabled and aftermath: life_bar.scale_x=max(.001,aftermath.fire.health*.01)

pause_panel=Entity(parent=camera.ui,enabled=False,z=-.3)
Entity(parent=pause_panel,model='quad',scale=(5,2),color=color.rgba32(0,0,0,235),z=.1)
Text(parent=pause_panel,text='PAUSED',origin=(0,0),y=.24,scale=2)
def start_game():
    global alarm,dark,wind
    if not menu.enabled:
        return
    if wind in audio_instances:
        stop_sound(wind)
    wind=sound("wind",True)
    desktop.polar.root.enabled=False
    world.show();menu.enabled=False; player.enabled=True; mouse.locked=True
    camera.parent=player.camera_pivot;camera.position=(0,0,0);camera.rotation=(0,0,0);camera.fov=settings['fov']
    player.cursor.enabled=True; alarm=sound('alarm',True); dark=.8
    present()

def finish_game():
    setphase('end')
    player.enabled = False
    player.cursor.enabled = False
    mouse.locked = False
    for audio in audio_instances[:]:
        stop_sound(audio)
    shade.color = color.black
    for effect in (vignette, frost, grain, soft_haze):
        effect.enabled = False
    credits.enabled = True
    mute_notice.enabled = False
    credits.text = 'SEAL: THE ICE CIRCLE\n\nThe End\n\nStory & original seal: creator\n\nESC - Main menu'
    hint.text = hud.text = chapter.text = subtitle.text = ''


def return_to_menu():
    global alarm, noise, bath_sound, freeze, dark, aftermath
    morning.cleanup()
    credits.scale=2
    camera.fov=settings['fov']
    clock.text=''
    aftermath = None
    camera.parent=player.camera_pivot
    camera.position=(0,0,0);camera.rotation=(0,0,0)
    scene.set_shader_input('burn_age',0.)
    if lens_active:camera.set_shader_input('desaturate',.24)
    player.speed = 1.75
    alarm = noise = bath_sound = None
    freeze = dark = 0
    visited.clear()
    stations.reset()
    announce('', 0)
    credits.enabled = False
    mute_notice.enabled = False
    letter_text.text = FIRST_LETTER
    shade.color = color.clear
    frost.enabled = True
    menu.enabled = True
    setphase('wake')
    apartment()


def toggle_pause():
    if menu.enabled or phase=='end': return
    pause_panel.enabled=not pause_panel.enabled
    controllable = morning.walking if morning.active else phase not in ('fall_grass', 'seal_stars')
    if morning.active:
        morning.choice.enabled=phase=='charge' and not pause_panel.enabled and elapsed>1.2
        player.cursor.enabled=not pause_panel.enabled and controllable
    player.enabled = not pause_panel.enabled and controllable
    mouse.locked = not pause_panel.enabled and controllable
    apply_audio_mix()

Button(parent=pause_panel,text='RESUME',scale=(.28,.065),y=.05,on_click=toggle_pause,color=color.rgb32(40,40,40))
Button(parent=pause_panel,text='EXIT',scale=(.28,.065),y=-.15,on_click=application.quit,color=color.rgb32(40,40,40))

options=Entity(parent=camera.ui,enabled=False,z=-.5)
Entity(parent=options,model='quad',scale=(5,2),color=color.rgb32(6,21,32),z=.1)
Text(parent=options,text='SETTINGS',origin=(0,0),y=.37,scale=2)
option_buttons={}
def refresh_options():
    for key, button in option_buttons.items():
        value = settings[key]
        label = 'SEAL MODEL' if key == 'seal' else key.upper()
        if key=='footsteps':
            label='ШАГИ' if settings['language']=='ru' else 'FOOTSTEPS'
            value=({'auto':'Авто (выкл.)','on':'Вкл.','off':'Выкл.'} if settings['language']=='ru' else {'auto':'Auto (off)','on':'On','off':'Off'})[value]
        elif key=='quality':
            value=({'auto':'Авто','low':'Низкая','medium':'Средняя','high':'Высокая'}[value] if settings['language']=='ru' else value.title())
        elif key=='relief':
            if settings['language']=='ru':
                label='РЕЛЬЕФ'
                value={'off':'Выкл.','medium':'Средний','high':'Высокий'}[value]
            else:
                label='NORMAL MAPS'
                value=value.title()
        elif key=='textures':value=f'{value} × {value}'
        elif key=='ssr':
            label='SSR НА ЛЬДУ' if settings['language']=='ru' else 'ICE SSR'
            value=('Вкл.' if value else 'Выкл.') if settings['language']=='ru' else ('On' if value else 'Off')
        elif key=='fov':
            label='УГОЛ ОБЗОРА' if settings['language']=='ru' else 'FOV'
            value=str(value)+'°'
        elif key=='brightness':value=f'{value}%'
        elif key == 'volume':
            value = str(round(value * 100)) + '%'
        elif key == 'language':
            value = 'Русский' if value == 'ru' else 'English'
        button.text = label + ': ' + str(value)
def change_option(key):
    if key=='footsteps':
        settings[key]={'auto':'on','on':'off','off':'auto'}[settings[key]]
        player.walked=0
        if settings[key]!='on':
            for audio in audio_instances[:]:
                if getattr(audio,'clip_key','').startswith('step'):stop_sound(audio)
    elif key == 'language':
        settings[key] = 'en' if settings[key] == 'ru' else 'ru'
        configure(settings[key])
    elif key=='seal': settings[key]='generated' if settings[key]=='original' else 'original'
    elif key == 'volume':
        percent = round(settings[key] * 100)
        settings[key] = 0.0 if percent >= 100 else ((percent // 10) + 1) / 10
    elif key=='fov':
        settings[key]=60 if settings[key]>=110 else settings[key]+5
        if camera.parent==player.camera_pivot:camera.fov=settings[key]
    elif key=='fps':settings[key]={60:120,120:144,144:165,165:60}[settings[key]]
    elif key=='brightness':settings[key]=85 if settings[key]==135 else settings[key]+10
    elif key=='quality':
        settings[key]={'auto':'low','low':'medium','medium':'high','high':'auto'}[settings[key]]
        lighting.level=quality(settings,app)
        if aftermath and phase=='fire_exit':aftermath.fire.rebuild()
    elif key=='relief':
        settings[key]={'off':'medium','medium':'high','high':'off'}[settings[key]]
        apply_relief()
    elif key=='textures':
        prev_rough={material(k+s) for k in set(surfaces.values())|{'wall'} for s in ('_rough','_normal')}
        settings[key]={256:512,512:1024,1024:256}[settings[key]]
        old={e.model.getTexture() for e in list(surfaces) if not e.is_empty() and e.model}
        old.add(material('char'));old.update(prev_rough)
        material.cache_clear()
        refresh_maps()
        for t in old:
            if t:TexturePool.releaseTexture(t)
    elif key=='sensitivity': settings[key]=20 if settings[key]>=80 else settings[key]+20
    else: settings[key]=not settings[key]
    player.mouse_sensitivity=Vec2(settings['sensitivity'],settings['sensitivity'])
    if key=='fullscreen' and not SMOKE: window.fullscreen=settings['fullscreen']
    lighting.update(0)
    present()
    apply_audio_mix()
    if not write_settings(settings_path, settings):
        settings_status.text = 'Could not save settings.'
    else:
        settings_status.text = ''
    refresh_options()
options_from_menu=False
def open_options():
    global options_from_menu
    options_from_menu=menu.enabled
    menu.enabled=False; pause_panel.enabled=False
    options.enabled=True
    apply_audio_mix()
    settings_status.text = ''
    refresh_options()
def close_options():
    options.enabled=False
    if options_from_menu:
        menu.enabled=True
        player.enabled=False; mouse.locked=False; player.cursor.enabled=False
        if 'tv' not in horror or getattr(seal,'variant',None)!=settings['seal']:apartment()
        desktop.show()
    else:
        pause_panel.enabled=True
    apply_audio_mix()
for i,key in enumerate(('language','seal','volume','sensitivity','effects','hints','fullscreen','blur','quality','textures','fps','stats','brightness','footsteps','relief','ssr','fov')):
    option_buttons[key]=Button(parent=options,scale=(.545,.059),x=(-.287 if i%2==0 else .287),y=.293-(i//2)*.066,on_click=Func(change_option,key),color=color.rgb32(22,53,68))
Text(parent=options,text='Seal selection applies on next scene (or Begin).',origin=(0,0),y=-.282,scale=.8)
settings_status = Text(parent=options, origin=(0, 0), y=-.315, scale=.8, color=color.rgb32(235, 171, 130))
Button(parent=options,text='BACK',scale=(.25,.06),y=-.37,on_click=close_options)
Button(parent=pause_panel,text='SETTINGS',scale=(.28,.065),y=-.05,on_click=open_options,color=color.rgb32(40,40,40))
player.mouse_sensitivity=Vec2(settings['sensitivity'],settings['sensitivity'])
if not SMOKE: window.fullscreen=settings['fullscreen']
from panda3d.core import ClockObject
ClockObject.getGlobalClock().setMode(ClockObject.MLimited)
ClockObject.getGlobalClock().setFrameRate(60)

bathroom=Bathroom(globals())
stations = StoryStations(globals())
from second_morning import SecondMorning
morning=SecondMorning(globals())
init_lens()
apartment(); clock.text=''; player.enabled=False; mouse.locked=False; player.cursor.enabled=False
desktop=DesktopMenu(globals())
desktop.show()
if SMOKE:
    if '--arc-test' in sys.argv:
        import ursina
        start_game()
        begin_aftermath()
        player.position=home_pos((5.2,.03,-.22))
        player.rotation_y=146
        for i in range(84):
            ursina.time.dt=.025
            update()
            if i in (14,29,80):
                if i==14:assert aftermath.collapse.breaker.stunned
                if i==29:assert shade.color.a>.98
                if i==80:assert not aftermath.collapse.breaker.stunned and player.speed<.63
                for _ in range(5):app.graphicsEngine.renderFrame()
                if os.getenv('SEAL_SCREENSHOTS'):
                    app.win.getScreenshot().write(Filename.fromOsSpecific(str(Path(os.environ['SEAL_SCREENSHOTS'])/f'arc-{i}.png')))
        print('ARC PASS')
        sys.exit(0)
    if '--storm-test' in sys.argv:
        from storm_test import check
        check(globals())
        sys.exit(0)
    if '--polar-test' in sys.argv:
        from polar_check import check
        check(globals())
        sys.exit(0)
    if '--nexus-test' in sys.argv:
        import json
        assert settings_path.is_file()
        config=json.loads(settings_path.read_text(encoding='utf-8-sig'))
        for k in config.keys() & settings.keys():
            assert settings[k]==config[k],k
        assert settings['ssr'] and lens_active
        start_game()
        ice()
        lighting.update(.016)
        present()
        assert active_cap==settings['fps']
        assert material('ice_normal').getXSize()==settings['textures']
        for _ in range(4):app.graphicsEngine.renderFrame()
        print('NEXUS PASS',settings)
        sys.exit(0)
    if '--print-test' in sys.argv:
        from print_test import run
        run(globals())
        sys.exit(0)
    if '--shift-test' in sys.argv:
        from shift_test import run
        run(globals())
        sys.exit(0)
    if '--lost-test' in sys.argv:
        from lost_test import run
        run(globals())
        sys.exit(0)
    if '--second' in sys.argv:
        from second_test import run_second
        run_second(globals())
        sys.exit(0)
    if '--render' in sys.argv:
        from render_test import capture
        capture(globals())
        sys.exit(0)
    if '--title' in sys.argv:
        from panda3d.core import Filename
        for i in range(4):
            desktop.update(.016);app.graphicsEngine.renderFrame()
        app.win.getScreenshot().write(Filename.fromOsSpecific(str(Path(os.environ['SEAL_SCREENSHOTS'])/'title.png')))
        sys.exit(0)
    if '--bench' in sys.argv:
        from profile_game import run
        run(globals())
        sys.exit(0)
    from smoke_test import run_smoke
    run_smoke(globals())
else:
    if '--night-shift' in sys.argv:
        from night_shift import Shift
        morning.begin(True)
        morning.bed=None
        morning.shift=Shift(morning)
    elif '--memories' in sys.argv:
        from lost import Memory
        morning.begin(True)
        morning.bed=None
        morning.memory=Memory(morning)
        morning.memory.old_home()
    elif '--second-night' in sys.argv:
        morning.begin(True)
    elif '--fire-scene' in sys.argv:
        start_game()
        begin_aftermath()
    app.run()
