"""Original low-poly OBJ props. Run from game folder to regenerate editable models."""
from pathlib import Path
from math import sin,cos,tau,pi
ROOT=Path(__file__).resolve().parent/'resources/models/liminal'
ROOT.mkdir(parents=True,exist_ok=True)
PALETTE={'ivory':(.89,.89,.87),'rim':(.72,.73,.72),'cavity':(.27,.28,.29),'chrome':(.70,.71,.72),'black':(.15,.15,.15),'cloth':(.72,.72,.70),'fold':(.56,.56,.55),'skin':(.73,.75,.76),'belly':(.88,.88,.86),'flipper':(.58,.61,.63),'eye':(.045,.045,.045),'nose':(.20,.20,.21),'highlight':(.95,.95,.95),'wood':(.57,.54,.51),'paper':(.87,.85,.80)}
class Obj:
    def __init__(self,name):
        self.name=name;self.v=[];self.f=[]
    def face(self,points,mat,uv=None):
        i=len(self.v)+1; self.v.extend(points)
        if uv is None: uv=[(0,0),(1,0),(1,1),(0,1)][:len(points)]
        self.f.append((i,len(points),mat,uv))
    def profile(self,rings,mat,sides=12,axis='y',center=(0,0,0),phase=0):
        # rings: axial position, radius on two axes; optional material of next strip
        def p(r,i):
            a=tau*i/sides+phase
            x,y,z=(r[1]*cos(a),r[0],r[2]*sin(a)) if axis=='y' else (r[1]*cos(a),r[2]*sin(a),r[0])
            return x+center[0],y+center[1],z+center[2]
        for j in range(len(rings)-1):
            a,b=rings[j:j+2]
            for i in range(sides):
                m=a[3] if len(a)>3 else mat
                if a[1]==0:
                    self.face([p(a,i),p(b,i+1),p(b,i)],m,[(.5,0),(1,1),(0,1)])
                elif b[1]==0:
                    self.face([p(a,i),p(a,i+1),p(b,i)],m,[(0,0),(1,0),(.5,1)])
                else:
                    self.face([p(a,i),p(a,i+1),p(b,i+1),p(b,i)],m,[(i/sides,j/(len(rings)-1)),((i+1)/sides,j/(len(rings)-1)),((i+1)/sides,(j+1)/(len(rings)-1)),(i/sides,(j+1)/(len(rings)-1))])
    def ellipsoid(self,center,size,mat,sides=12,steps=7):
        self.profile([(size[1]*cos(pi*j/steps),size[0]*sin(pi*j/steps) if j not in (0,steps) else 0,size[2]*sin(pi*j/steps)) for j in range(steps+1)],mat,sides,center=center)
    def write(self):
        p=ROOT/(self.name+'.obj')
        lines=['# Original Seal: The Ice Circle game asset','mtllib liminal.mtl']
        for x,y,z in self.v: lines.append(f'v {x:.6f} {y:.6f} {-z:.6f}')
        for i,n,m,uv in self.f:
            lines += [f'vt {u:.6f} {v:.6f}' for u,v in uv]
        last=None
        for i,n,m,uv in self.f:
            if last!=m: lines.append('usemtl '+m);last=m
            lines.append('f '+' '.join(f'{j}/{j}' for j in range(i,i+n)))
        p.write_text('\n'.join(lines)+'\n')
def model(name,fn):
    o=Obj(name);fn(o);o.write()
def lamp(o):
    o.profile([(0,0,0),(.006,.16,.14),(.035,.16,.14),(.05,.12,.11),(.05,0,0)],'black',12)
    o.profile([(.04,.024,.024),(.28,.024,.024),(.30,.018,.018)],'chrome',9,center=(.02,0,0))
    o.profile([(.23,.17,.15),(.25,.175,.155),(.42,.085,.08),(.44,.08,.075),(.44,.065,.06),(.27,.15,.13),(.23,.17,.15)],'cloth',12,center=(.06,0,0))
    o.ellipsoid((.06,.30,0),(.035,.06,.036),'ivory',8,5)
def kettle(o):
    o.profile([(0,0,0),(.01,.12,.11),(.04,.14,.13),(.15,.15,.14),(.23,.1,.095),(.235,.05,.05),(.24,0,0)],'chrome',12)
    o.profile([(.235,0,0),(.24,.065,.06),(.253,.065,.06),(.26,.025,.025),(.29,.025,.025),(.30,0,0)],'black',10)
    for j in range(8):
        a=pi*j/7
        o.ellipsoid((.145+sin(a)*.08,.12+cos(a)*.092,0),(.025,.028,.025),'black',8,4)
    o.profile([(-.045,.04,.035),(-.12,.045,.035),(-.18,.055,.04),(-.22,.035,.031)],'chrome',8,axis='z',center=(-.02,.16,0))
def plate(o):
    o.profile([(0,0,0),(.008,.09,.09),(.023,.145,.145),(.035,.15,.15),(.036,.135,.135),(.019,.094,.094),(.017,0,0)],'ivory',24)
def cup(o):
    o.profile([(0,0,0),(.005,.05,.05),(.10,.06,.06),(.115,.06,.06),(.115,.052,.052),(.02,.041,.041),(.02,0,0)],'ivory',16)
    for j in range(9):
        a=pi*j/8
        o.ellipsoid((.054+sin(a)*.041,.057+cos(a)*.038,0),(.012,.013,.012),'ivory',8,4)
def toilet(o):
    o.profile([(0,0,0),(.025,.16,.20),(.17,.13,.15),(.28,.18,.22),(.39,.24,.30),(.46,.24,.30),(.48,.20,.25),(.46,.18,.23,'cavity'),(.33,.11,.14),(.29,0,0)],'ivory',20)
    o.profile([(.48,.23,.29),(.515,.23,.29),(.52,.19,.24),(.49,.18,.23),(.48,.23,.29)],'rim',20)
    o.ellipsoid((0,.70,-.23),(.24,.22,.13),'ivory',12,6)
    o.profile([(.91,.04,.04),(.93,.04,.04),(.93,0,0)],'chrome',12,center=(0,0,-.23))
def sink(o):
    o.profile([(0,0,0),(.02,.14,.13),(.53,.08,.08),(.64,.13,.10),(.72,.29,.25),(.78,.33,.29),(.80,.34,.30),(.80,.29,.25),(.74,.24,.20,'cavity'),(.69,.10,.10),(.69,0,0)],'ivory',20)
    o.profile([(.8,.038,.038),(.97,.035,.035),(1,.025,.025)],'chrome',10,center=(0,0,-.19))
    o.profile([(-.19,.027,.027),(-.09,.028,.028),(-.05,.025,.025)],'chrome',10,axis='z',center=(0,.99,0))
def pillow(o):
    o.ellipsoid((0,.085,0),(.34,.085,.20),'cloth',16,8)
def blanket(o):
    # draped quilt, actual surface topology with creases, hanging edge
    def p(i,j):
        x=(i/14-.5)*1.47; z=(j/18-.5)*1.08
        edge=max(0,abs(x)-.60)/.135
        y=.09+.024*sin(i*1.8+j*.58)+.013*cos(j*1.2)-.25*edge**1.4
        return (x,y,z)
    for i in range(14):
        for j in range(18):
            o.face([p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)],'fold' if i in (0,13) or j in (0,17) else 'cloth')
def seal(o):
    # tapered organic body, head and snout, no intersecting spheres for the torso.
    rings=[(-.62,0,0),(-.59,.070,.065),(-.53,.12,.10),(-.45,.16,.16),(-.33,.17,.18),(-.16,.22,.20),(.08,.235,.205),(.28,.19,.17),(.43,.11,.09),(.50,.045,.045),(.51,0,0)]
    # y center moves so the belly rests just over the ground
    def pt(r,i):
        a=tau*i/16; ycenter=.25 if r[0]<-.23 else .21
        return (r[1]*cos(a),ycenter+r[2]*sin(a),r[0])
    for j in range(len(rings)-1):
        a,b=rings[j:j+2]
        for i in range(16):
            mat='belly' if 9<=i<=14 else 'skin'
            if a[1]==0: o.face([pt(a,i),pt(b,i+1),pt(b,i)],mat)
            elif b[1]==0: o.face([pt(a,i),pt(a,i+1),pt(b,i)],mat)
            else: o.face([pt(a,i),pt(a,i+1),pt(b,i+1),pt(b,i)],mat)
    for sign in (-1,1):
        o.ellipsoid((sign*.112,.321,-.465),(.035,.043,.032),'eye',10,6)
        o.ellipsoid((sign*.122,.334,-.488),(.009,.010,.009),'highlight',8,4)
        o.ellipsoid((sign*.055,.237,-.592),(.068,.057,.041),'belly',10,6)
        for i in range(3):
            o.ellipsoid((sign*(.069+i*.024),.24-i*.012,-.618+i*.012),(.009,.008,.006),'nose',6,4)
    o.ellipsoid((0,.282,-.622),(.045,.025,.025),'nose',10,5)
def fin(o):
    o.profile([(0,0,0),(.055,.075,.037),(.15,.09,.028),(.26,.064,.014),(.32,.008,.008),(.33,0,0)],'flipper',10,axis='z',center=(0,0,0))
def tail(o):
    o.profile([(0,0,0),(.035,.06,.028),(.14,.075,.025),(.22,.055,.014),(.26,0,0)],'flipper',10,axis='z')
def matwrite():
    s=[]
    for n,c in PALETTE.items():
        s += ['newmtl '+n,'Kd '+' '.join(map(str,c)),'illum 1','']
        if n in ('cloth','fold'): s.append('map_Kd ../ps1/cloth_liminal.png')
    (ROOT/'liminal.mtl').write_text('\n'.join(s)+'\n')
if __name__=='__main__':
    matwrite()
    for name,fn in [('lamp',lamp),('kettle',kettle),('plate',plate),('cup',cup),('toilet',toilet),('sink',sink),('pillow',pillow),('blanket',blanket),('seal_body',seal),('seal_flipper',fin),('seal_tail',tail)]: model(name,fn)

# Upholstered surfaces: rounded rectangle topology, not scaled primitives.
def padded_box(o,center,size,mat='cloth',r=.12):
    w,h,d=size; x,y,z=center
    rings=[]
    for yy,k in [(-.5,.87),(-.40,1),(.38,1),(.5,.87)]:
        ring=[]
        for cx,cz,start in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)]:
            for j in range(4):
                a=(start+j*30)*pi/180
                ring.append((x+(cx+r*cos(a))*k,y+h*yy,z+(cz+r*sin(a))*k))
        rings.append(ring)
    n=len(rings[0])
    for k in range(len(rings)-1):
        for i in range(n):
            j=(i+1)%n
            o.face([rings[k][i],rings[k][j],rings[k+1][j],rings[k+1][i]],mat)
    for ring in (rings[0],rings[-1]):
        for i in range(n):
            o.face([(x,ring[0][1],z),ring[i],ring[(i+1)%n]],mat)
def bed_frame(o):
    padded_box(o,(0,.37,0),(1.60,.38,2.10),'wood',.08)
    padded_box(o,(0,.67,0),(1.49,.30,2.00),'ivory',.11)
    padded_box(o,(0,.86,1.03),(1.65,1.15,.15),'wood',.06)
    for x in (-.65,.65):
        for z in (-.85,.85):
            o.profile([(0,.055,.055),(.22,.06,.06)],'wood',8,center=(x,0,z))
def sofa(o):
    padded_box(o,(0,.32,0),(2.12,.42,.84),'fold',.12)
    padded_box(o,(0,.83,.31),(2.03,.64,.23),'fold',.10)
    for x in (-.63,0,.63):
        padded_box(o,(x,.59,-.07),(.59,.19,.65),'cloth',.09)
        padded_box(o,(x,.91,.24),(.59,.49,.16),'cloth',.075)
    for x in (-.98,.98):
        padded_box(o,(x,.65,-.02),(.22,.48,.81),'fold',.09)
    for x in (-.81,.81):
        for z in (-.28,.28):
            o.profile([(0,.045,.045),(.13,.052,.052)],'wood',8,center=(x,0,z))
if __name__=='__main__':
    model('bed_frame',bed_frame)
    model('sofa',sofa)
def knife_blade(o):
    profile=[(-.040,0),(.036,0),(.030,.238),(.004,.356),(-.040,.267)]
    top=[(x,.009,z) for x,z in profile]
    bottom=[(x,-.009,z) for x,z in profile]
    for poly in (top,bottom):
        for i in range(1,len(poly)-1): o.face([poly[0],poly[i],poly[i+1]],'chrome')
    for i in range(len(profile)):
        j=(i+1)%len(profile)
        o.face([top[i],top[j],bottom[j],bottom[i]],'highlight' if i in (1,2) else 'rim')
if __name__=='__main__': model('knife_blade',knife_blade)
