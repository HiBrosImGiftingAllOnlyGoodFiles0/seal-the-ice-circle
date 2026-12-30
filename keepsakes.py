"""Small environmental stories. All static faces share their room's material batches."""
from math import pi, sin, cos
from ursina import Vec3, color


def face(group, pts, tint, finish=''):
    v,uv,c=group.buffers[finish]
    v.extend(pts)
    uv.extend([(0,0),(1,0),(1,1)])
    c.extend([color.rgb32(*tint)]*3)


def pot(group,x,y,z,scale=1):
    def pt(a,h,r):
        return Vec3(x+r*scale*cos(a),y+h*scale,z+r*scale*sin(a))
    for i in range(16):
        a,b=i*pi/8,(i+1)*pi/8
        for low,high,r1,r2,base in [(0,.22,.128,.177,(173,84,51)),(.21,.25,.19,.19,(206,130,84))]:
            tint=tuple(int(t*(.84-.16*sin(a))) for t in base)
            v,w=pt(a,low,r1),pt(b,low,r1)
            u,t=pt(a,high,r2),pt(b,high,r2)
            face(group,[v,w,t],tint)
            face(group,[v,t,u],tint)
        face(group,[pt(a,.25,.19),pt(b,.25,.19),pt(0,.25,0)],(49,35,27))
    for i in range(14):
        a=i*2.39996
        h=.59+.18*cos(i*3.5)
        r=.36+.10*sin(i*2.7)
        start=pt(a,.24,.015)
        elbow=pt(a,h*.78,r*.45)
        end=pt(a,h,r)
        mid=pt(a,h*.9,r*.75)
        left=pt(a-.36,h*.85,r*.69)
        right=pt(a+.36,h*.85,r*.69)
        group.cable([start,elbow],.009*scale,(60,88,61))
        for side,tint in [(left,(85,146,102)),(right,(49,99,73))]:
            face(group,[elbow,mid,side],tint)
            face(group,[side,mid,end],tint)


def photos(group,x,z):
    # The skyline in the prints slowly sinks below the water.
    b=group.box
    points=[]
    for k in range(13):
        t=k/12
        points.append((x,2.03-.19*sin(pi*t),z+2.26*t))
    group.cable(points,.009,(42,32,22))
    for j in range(4):
        _,y,cz=points[1+j*3]
        b((x+.015,y-.159,cz),(.015,.317,.36),(232,218,186))
        b((x+.026,y-.142,cz),(.01,.241,.316),(85,131,154))
        for k in range(6):
            high=.085+.055*cos(k*1.89)
            b((x+.035,y-.249+high*.5,cz-.126+k*.05),(.009,high,.05),(31,56,73))
        b((x+.045,y-.25+.024*j,cz),(.012,.02+.048*j,.312),(45,83,97))
        b((x+.051,y-.009,cz),(.04,.082,.038),(189,117,57),'oak')
        b((x+.052,y-.08,cz+.086),(.009,.04,.055),(248,195,115))


def runner(group):
    b=group.box
    dark=(51,63,72);red=(139,66,48);gold=(212,165,105)
    x,z=3.35,4.7
    # Each coloured band is a flat ring with an empty middle. Coplanar
    # overlapping layers would flicker in the distance on 16-bit depth.
    def ring(cx,cz,w,d,inset,tint,diamond=False):
        def corners(w,d):
            if diamond:
                return [(cx+dx,.012,cz+dz) for dx,dz in [(w,0),(0,d),(-w,0),(0,-d)]]
            return [(cx+dx,.012,cz+dz) for dx,dz in [(w,d),(-w,d),(-w,-d),(w,-d)]]
        p=corners(w,d);q=corners(w-inset,d-inset)
        for i in range(4):
            face(group,[p[i-1],p[i],q[i]],tint,'cloth')
            face(group,[q[i],q[i-1],p[i-1]],tint,'cloth')
    b((x,.004,z),(3.16,.008,2.09),dark,'cloth')
    for i,tint in enumerate([red,gold,dark,red,gold]):
        ring(x,z,1.58-i*.048,1.045-i*.048,.048,tint)
    for side in (-1,1):
        for j in range(30):
            b((x+side*1.63,.006,z-.98+.067*j),(.105+.018*sin(j),.006,.036),gold)
    for i in range(5):
        for j in range(3):
            for k,tint in enumerate([red,gold]):
                size=.226-.071*k
                ring(x+(i-2)*.518,z+(j-1)*.51,size,size,.071,tint,True)


def home(g,group):
    b=group.box
    dark=(45,53,59);brass=(201,147,83);cream=(229,220,194)
    # Enamel panels use actual ceramic maps, including the grout.
    for x,z,w in [(7.124,-5.45,.89),(7.124,-2.55,.89),(10.875,-4,3.8)]:
        b((x,1.205,z),(.035,2.41,w),(176,207,212),'tile')
    for z in (-5.876,-2.124):
        b((9,1.205,z),(3.8,2.41,.033),(176,207,212),'tile')
    # Pipe brackets, elbows and an extractor over the washer.
    for x in (9.58,9.74):
        group.cable([(x,.04,-5.778),(x,2.27,-5.778),(x,2.33,-5.84)],.036,(123,139,135))
        for y in (.28,1.13,2.15):
            b((x,y,-5.787),(.099,.044,.145),brass,'steel')
    b((7.94,2.09,-5.81),(.59,.4,.074),cream,'steel')
    for i in range(8):
        b((7.94,1.974+i*.035,-5.763),(.46,.018,.021),dark)
    if g['ruined']:return
    # The pins and prints stay against the wall, out of the doorway.
    photos(group,-1.858,5.33)
    if g['collapse']:return
    photos(group,-10.84,3.16)
    runner(group)
    pot(group,5.11,.945,7.45,1.06)
    pot(group,-7.99,.816,1.49,.83)
    pot(group,.31,1.462,7.721,.49)
    # Folded, fringed throw over the far armrest.
    for i,tint in enumerate([(122,67,54),(176,92,57),(212,170,113),(176,92,57),(122,67,54)]):
        x=2.052+i*.068
        b((x,.691,6.71),(.069,.029,.79),tint,'cloth')
        b((x,.422,6.327),(.069,.528,.032),tint,'cloth')
        for j in range(3):
            b((x-.022+j*.022,.137+.01*sin(j+i),6.325),(.012,.061,.014),cream)
    # A parcel of cassettes, a pencil, two pages and a tea stain.
    for i in range(3):
        y=.97+i*.055
        b((4.48,y,7.41),(.379,.05,.24),dark,'steel')
        b((4.48,y,7.283),(.305,.033,.014),cream if i!=2 else brass)
    for i in range(2):
        b((3.46+i*.044,.758+i*.005,4.78),(.37,.005,.282),cream,yaw=9-i*9)
    for j in range(7):
        b((3.49,.767,4.696+j*.025),(.195+.048*sin(j),.002,.008),(100,83,69))
    b((3.86,.768,4.735),(.021,.022,.315),brass,yaw=22)
    for i in range(13):
        a=i*.365
        b((3.708+.139*cos(a),.755,4.5+.139*sin(a)),(.023,.007,.049),(103,70,47),yaw=-i*20.9)
    # A station clock over the entrance sideboard.
    clock(group,1.99,1.886,.143,.392,back=True)


def clock(group,x,y,z,r,back=False):
    # Dial in the wall's XY plane. All the clocks stopped at 02:17.
    side=1 if back else -1
    for i in range(48):
        a=i*pi/24
        def on(angle,rad,depth):
            return (x-side*r*rad*sin(angle),y+r*rad*cos(angle),z+side*depth)
        face(group,[on(0,0,.02),on(a,.97,.02),on(a+pi/24,.97,.02)],(201,195,168))
        group.cable([on(a,1,.026),on(a+pi/24,1,.026)],.055*r,(47,54,60))
        if i%4==0:group.cable([on(a,.75,.029),on(a,.89,.029)],.033*r,(50,43,39))
    for minute,length,tint in [(11.42,.55,(36,47,49)),(17,.77,(37,44,45)),(46,.89,(170,42,26))]:
        group.cable([on(0,0,.044),on(minute*pi/30,length,.044)],r*(.019 if minute==46 else .04),tint)
