"""The letter house, bell garden and footbridge. Coordinates are in cm."""
from math import pi, sin, cos, sqrt
from random import Random

from artkit import group, atlas_uv, tint, box, rod, beam, quad, tri, ball, ring


R = Random(852)
ink = Random(8042)
WALNUT, BARK, CEDAR, HONEY = '553433', '764439', '9C5840', 'C98253'
PALE, IVORY, OCHRE = 'F3CE93', 'FFE3B0', 'D69C60'
GILT, BRASS, IRON = 'FFCE65', 'B27032', '3D434C'
PINE, SEA, MINT = '184B50', '207170', '439488'
CLAY = ['A25847','B05B46','CD7955','BD6249','BD6349','D07A59','BF674A']
FERN = ['45673D', '6B8A39', '899D35', 'AABA45', 'B2C650', '8FA63C']
STONE = ['A58070', '9D7772', 'AF8A76', 'C7A18F', 'BDA08A']


def off(p, dx=0, dy=0, dz=0):
    return p[0]+dx, p[1]+dy, p[2]+dz


def crown(c, radius, theta):
    return off(c, radius*cos(theta), 0, radius*sin(theta))


def walk_z(x):
    return 8+30*(1-(x/215)**2)


def build():
    R.seed(852)
    ink.seed(8042)
    cottage()
    belfry()
    bridge()
    verges()


def vine(a, b, sag, count, size=10, blooms=False):
    """Cascading leaves spaced along a drooping runner."""
    prev=a
    for i in range(count+1):
        t=i/count
        p=tuple(v*(1-t)+t*u for v,u in zip(a,b))
        p=off(p, 2*sin(9*t),-2, -sag*4*t*(1-t))
        if i:
            rod(prev,p,size*.105,'63793B',4)
        prev=p
        for j in (-1,1):
            s=R.uniform(.57,1.5)*size
            q=off(p,j*s*.5, -s*.45, R.uniform(-.3,.4)*s)
            end=off(q,j*s*.5,-s*.16,-s*.77)
            left=off(q,-s*.49*j,0,-s*.28)
            right=off(q,s*.35*j,0,s*.3)
            col=R.choice(FERN)
            quad(p,left,end,right,[col,tint(col,1.13),tint(col,1.08),col],w=[0,.06,.1,.06])
        if blooms and R.random()<.38:
            ball(off(p,0,-5,3),(4.5,3.8,4.5),R.choice(['FFA36D','FFECA3','FFFAD6']),5,3)


def lamp(p,s=1):
    def at(z):
        return off(p,0,0,z*s)
    rod(at(-13),at(12),10*s,'!ffbe52',6,r2=8*s)
    rod(at(-17),at(-12),8*s,IRON,6,r2=12*s)
    rod(at(11),at(21),14*s,PINE,6,r2=4*s)
    rod(at(20),at(24),4*s,BRASS,6)
    for i in range(6):
        a=i*pi/3
        rod(off(at(-12),10*s*cos(a),10*s*sin(a)),off(at(12),8*s*cos(a),8*s*sin(a)),1.1*s,BRASS,4)


def envelope(p, s=1):
    x,y,z=p
    box(p,(51*s,2*s,31*s),IVORY)
    for i in (-1,1):
        beam(off(p,i*24*s,-2*s,14*s),off(p,0,-2*s,-2*s),2*s,2*s,CEDAR)
        beam(off(p,i*24*s,-2*s,-14*s),off(p,i*7*s,-2*s,1*s),1.6*s,1.6*s,CEDAR)
    rod(off(p,0,-2*s,-2*s),off(p,0,-5*s,-2*s),5*s,'B6362A',8)


def arch(p, width, spring, thick, trim, fill):
    """A filled round arch standing on p."""
    x,y,z=p
    c=off(p,dz=spring)
    r=width*.5
    box(off(p,dz=spring*.5),(width,6,spring),fill)
    for i in (-1,1):
        box(off(p,i*r,-3,spring*.5),(thick,8,spring+2),trim)
    for i in range(12):
        a,b=crown(c,r,i*pi/12),crown(c,r,(i+1)*pi/12)
        tri(c,a,b,fill)
        beam(off(a,0,-3),off(b,0,-3),8,thick,trim)


def swash(p, axis, width, col):
    """A small bristle-shaped, tapering patch on a 3D surface."""
    def corner(t,d):
        return tuple(v+t*a+d*b for v,a,b in zip(p,axis,width))
    quad(corner(0,0),corner(.24,-.74),corner(.91,-.42),corner(.65,.75),col)
    tri(corner(.34,.20),corner(.75,-.45),corner(1.18,-.18),col)


def creeper(p,length,lean,scale):
    """A few loose bunches of leaves drooping down the eaves."""
    x,y,z=p
    r=ink.uniform
    cols=['4e6747','627939','879640','bcc84d','e0d774']
    count=max(4,int(length/6))
    old=p
    for i in range(count):
        t=i/count
        q=(x+lean*t+4*sin(t*8),y-4*t,z-t*length)
        if i:rod(old,q,.83,'726337',4)
        old=q
        for sign in (-1,1):
            sz=r(7,16)*scale*(1-.45*t)
            v=sign*sz
            center=off(q,v*.35,-2,-.14*sz)
            end=off(q,v*.88,-4,-.88*sz)
            a=off(center,v*.47,0,.16*sz)
            b=off(center,-v*.39,-1,-.46*sz)
            n=ink.randint(0,3)
            quad(q,b,end,a,[cols[n],cols[n],cols[n+1],cols[n+1]],w=[0,.4,.75,.45])
            if n==3:swash(a,(-v*.34,-1,-.24*sz),(.53,0,1.3),'e5d777')


def tiled_roof(x, y0, y1, top, span, drop, courses):
    # The two slopes have continuous UVs. The lip and curved ridge have
    # separate geometry, so inked rows on the atlas never compete with a grid.
    big=span>150
    facets,along=(16,32) if big else (10,18)
    def surface(side,u,v):
        pitch=drop*(u+.116*sin(u*pi))
        ripple=sin(v*19+side*2)*1.7+sin(43*v)*1.18
        eave=pow(u,5)
        sideSpan=span+u*(8 if side<0 else -2)
        return (x+side*(sideSpan*u+eave*(ripple+5*sin(7*v))),
                y0+(y1-y0)*v+(3.4*sin(u*8+side)+2*sin(u*16))*u,
                top+9-pitch+eave*(1.6*ripple+side*4)+2*sin(v*8+u*3))
    for side in (-1,1):
        def uv(t,v):
            u=v if side==1 else 1-v
            if not big:u=.08+.50*u
            return atlas_uv(0,u,.014+.963*t if big else .037+.614*t)
        for i in range(facets):
            t,r=i/facets,(i+1)/facets
            for j in range(along):
                v,w=j/along,(j+1)/along
                corners=[(t,v),(r,v),(r,w),(t,w)]
                if side<0:corners.reverse()
                pts=[surface(side,a,b) for a,b in corners]
                quad(*pts,'CF6B4D',uv=[uv(a,b) for a,b in corners])
                if i==facets-1:
                    a,b=surface(side,1,v),surface(side,1,w)
                    quad(a,b,off(b,dz=-10),off(a,dz=-10),'854136')
                    rod(off(a,dz=-2),off(b,dz=-2),2.3,'DD8355',5)
                    beam(off(a,dz=-14),off(b,dz=-14),17,16,BARK)
            for v in [0,1]:
                a,b=surface(side,t,v),surface(side,r,v)
                beam(off(a,dz=-8),off(b,dz=-8),16,22,WALNUT)
                if v==0:
                    beam(off(a,dy=-8,dz=-3),off(b,dy=-8,dz=-3),10,14,HONEY)
                    rod(off(a,dy=-11,dz=2),off(b,dy=-11,dz=2),2.7,'EC9D63',6)
        if big:
            # Uneven moss patches against the lower lip.
            for t,v in [(1,.27),(.99,.34),(.955,.76),(.946,.74)]:
                if side==1 and v>.65:continue
                for j in range(8):
                    a=surface(side,t-ink.uniform(.0,.046),v+ink.uniform(-.048,.048))
                    swash(off(a,dz=2.6),(-side*6,ink.uniform(-6,7),3.5),(0,4,0),ink.choice(FERN))
    for j in range(courses):
        a=surface(1,0,j/courses)
        b=surface(1,0,(j+1)/courses)
        rod(off(a,dy=-5,dz=3),off(b,dy=1,dz=3),ink.uniform(10,14),R.choice(CLAY),9,r2=10)
    ball((x,y0-7,top+11),11,BRASS,8,4)


def cottage():
    group('Posthouse')
    x=465
    box((x,420,105),(364,300,196),PALE)
    for y in (270,570):
        tri((x-182,y,198),(x+182,y,198),(x,y,360),PALE)
    for z in (10,30):
        for j in range(10):
            box((x-166+j*37,267,z),(36,18,19),R.choice(STONE),(0,R.uniform(-2,2),0))
    box((x,262,41),(368,14,9),CEDAR)
    for side in (-1,1):
        for xx in (168,65):
            box((x+side*xx,263,109),(12,14,188),BARK,(0,1.4*side if xx==65 else -2.5*side,0))
        beam((x+side*166,260,147),(x+side*113,260,198),13,11,CEDAR)
        beam((x+side*107,262,201),(x+side*44,262,279),11,14,CEDAR)
        box((x+side*168,260,22),(24,26,45),R.choice(STONE))
    box((x,259,200),(379,20,15),BARK)
    box((x,256,209),(379,18,5),HONEY)
    box((x,258,279),(13,14,151),BARK)
    # Glass roundel and a brass mullion at the heart of the gable.
    p=(x,244,261)
    rod(off(p,0,6),p,32,'!ffb34e',20)
    ring(p,31,6,PINE,n=22)
    ring(off(p,0,-2),26,2,GILT,n=20)
    box(off(p,0,-4),(4,6,54),CEDAR)
    box(off(p,0,-4),(54,6,4),CEDAR)
    for side in (-1,1):
        xx=x+side*115
        arch((xx,250,74),59,52,9,WALNUT,'!ffb955')
        for j in (-1,1):
            box((xx+10*j,244,109),(4,5,66),BARK)
        for z in (100,125):
            box((xx,244,z),(57,5,4),BARK)
        for j in (-1,1):
            box((xx+j*38,244,102),(13,6,56),SEA)
            for z in (84,119):
                box((xx+j*38,240,z),(13,4,5),MINT)
        box((xx,243,72),(90,30,8),HONEY)
        box((xx,232,64),(74,22,18),CEDAR)
        vine((xx-35,221,74),(xx+35,221,74),6,11,9,True)
    arch((x,250,18),98,100,18,BARK,PINE)
    arch((x,245,18),86,100,7,HONEY,SEA)
    for j in range(-3,4):
        h=99+sqrt(43**2-(abs(j)*11+5)**2)
        box((x+11*j,240,18+h*.5),(10.15,5,h),'SeaDoor')
    ring((x,233,128),17,3,GILT,n=12)
    rod((x,236,128),(x,233,128),15,'!ffcd76',12)
    box((x,234,95),(35,8,9),BRASS)
    box((x,229,95),(29,2,4),WALNUT)
    ball((x+29,229,70),5.2,GILT,7,4)
    for z in (44,98):
        box((x-33,235,z),(17,7,5),IRON)
    # Leave the doorstep uneven, with a chipped nosing and staggered joints.
    stone=Random(947)
    for i,(y,z,w) in enumerate(((237,14,133),(210,8,153),(183,2,172))):
        cursor=x-.5*w+(2,-3,0)[i]
        box((x,y,z-3),(w,27,9),'83574B')
        for j in range(3+i%2):
            width=(w/(3+i%2)+stone.uniform(-6,6)) if j<2+i%2 else x+w*.5-cursor
            q=(cursor+width*.5,y+stone.uniform(-1.8,1.4),z+.3)
            box(q,(width-1,29,10),stone.choice(['CA976B','D6AE80','CB9978','EAC08F']),(0,stone.uniform(-2,2),stone.uniform(-2,2)))
            swash(off(q,-width*.39,-13,6),(width*.69,1,0),(.75,1.67,0),'F3CB94')
            cursor+=width
    for side in (-1,1):
        box((x+side*64,241,154),(7,35,7),IRON)
        lamp((x+side*64,223,132),.95)
    tiled_roof(x,228,594,359,214,166,12)
    # Clay chimney with a stepped collar.
    for j in range(-2,6):
        box((x+130+2.6*j,345,263+23*j),(46+2*sin(j),47,24),R.choice(['BE795A','AF6245','BD6C48']),(0,4,j%3-1))
        if j>=0:
            # Pale broken mortar and offset fired-brick faces.
            for a in (-1,1):
                if stone.random()<.72:
                    box((x+130+2.6*j+a*10,320,263+23*j),(stone.uniform(15,23),3,stone.uniform(13,18)),
                        stone.choice(['DA895C','9E5845','C07352','D99664']),(0,3,0))
            swash((x+113+2.6*j,317,274+23*j),(stone.uniform(19,39),0,-2),(0,0,1.45),'D5986D')
    box((x+129,345,253),(68,63,10),WALNUT,(0,33,0))
    box((x+129,345,257),(63,58,6),CEDAR,(0,33,0))
    box((x+145,345,396),(58,59,15),WALNUT)
    box((x+146,345,406),(62,63,8),HONEY)
    box((x+146,345,411),(39,39,4),IRON)
    for dx,dy in ((-175,55),(174,112)):
        vine((x+dx,221,225),(x+dx*.92,239,dy),22,16,15,True)
        vine((x+dx,219,225),(x+dx*.59,214,270),13,11,12)
    # Scuffed plaster, broken warm edges and cream flecks on the frame.
    for _ in range(76):
        dx=ink.uniform(-158,158)
        z=ink.uniform(76,326)
        if z>340-abs(dx)*.88 or (z<188 and (abs(dx)<66 or abs(dx)>82)):continue
        swash((x+dx,268,z),(ink.uniform(3,18),0,ink.uniform(-3,4)),(0,0,ink.uniform(.75,3.7)),
              ink.choice(['ffe6ad','ffd69f','e4ad7a','daac80']))
    for sign in (-1,1):
        for i in range(24):
            t=ink.uniform(.025,.88)
            h=359-166*(t+.13*sin(pi*t))
            r=ink.uniform(4,15)
            swash((x+sign*214*t,212,h+ink.uniform(-2,7)),(sign*r,0,-r*(.78+.29*cos(pi*t))),
                  (0,0,ink.uniform(.5,1.65)),ink.choice(['ecad68','9d5848','f1c687']))
        for _ in range(18):
            dx=ink.choice([65,168])
            swash((x+sign*dx+ink.uniform(-4,4),253,ink.uniform(57,182)),(.6,0,ink.uniform(3,14)),
                  (1,0,.35),ink.choice(['ba7860','885340','643a34']))
    for dx,height,drop,slope in [(-193,225,87,12),(-179,230,64,15),(-164,239,34,13),
                    (-130,264,31,-8),(183,221,70,-11),(162,237,47,10),(135,250,25,14)]:
        creeper((x+dx,202,height),drop,slope,.94)
    for dx,h in [(-195,61),(-181,45),(163,33),(182,72)]:
        creeper((x+dx,201,214),h,ink.uniform(-18,15),.86)
    for side in [-1,1]:
        for j in range(5):
            creeper((x+side*115+(j-2)*14,213,74),ink.uniform(12,27),-3,.69)
            for i in range(2):
                ball((x+side*115+(j-2)*14+ink.uniform(-6,6),208,ink.uniform(74,84)),
                     (3.3,3.1,3.2),ink.choice(['ffbc66','fff3ab','ff9262']),6,4)
    group('PostSign')
    # Hanging sign and wax seal.
    box((299,207,169),(11,13,60),BARK)
    beam((299,207,150),(260,207,189),7,8,BARK)
    box((263,207,190),(108,14,11),CEDAR)
    for dx in (-23,23):
        rod((251+dx,207,185),(251+dx,207,160),2,BRASS,5)
    box((251,207,138),(79,12,52),BRASS)
    box((251,201,138),(73,5,45),PINE)
    envelope((251,197,138))
    for z in (148,192):
        beam((299,207,z),(299,263,z),10,10,BARK)
    # Rounded-top red postbox.
    box((675,151,43),(13,13,94),BARK)
    box((675,151,8),(28,30,19),STONE[2])
    box((675,151,88),(58,43,38),'B4382D')
    rod((675,128,102),(675,175,102),29,'D64933',16)
    box((675,125,102),(46,7,8),WALNUT)
    box((675,122,107),(48,10,4),GILT)
    box((675,127,83),(28,3,12),IVORY)
    box((705,148,118),(4,5,53),BRASS)
    box((716,148,138),(23,5,13),'E55A36')


def belfry():
    group('Belfry')
    x,y=-425,345
    for d in (-1,1):
        a=x+88*d
        box((a,y,108),(21,24,216),CEDAR,(0,-2.6*d,0))
        box((a,y,13),(41,45,31),STONE[0])
        box((a,y,29),(34,35,8),BRASS)
        box((a,y,176),(26,29,12),BARK)
        for t in (-1,1):
            beam((a,y+t*42,9),(a,y,72),10,11,BARK)
        beam((a,y,130),(x+d*37,y,194),16,14,BARK)
        box((a,y,10),(28,106,15),CEDAR)
        ring((a,y-15,176),5,2,GILT,n=8,m=4)
    box((x,y,194),(238,29,22),WALNUT)
    box((x,y,205),(229,37,9),HONEY)
    tiled_roof(x,304,386,268,125,64,4)
    for dx in [-103,85,103]:
        creeper((x+dx,276,222),ink.uniform(34,65),ink.uniform(-18,12),.95)
    rod((x,y,194),(x,y,157),5,IRON)
    ring((x,y,161),9,4,BRASS)
    for z1,r1,z2,r2,col in [(87,42,95,42,GILT),(95,41,106,32,BRASS),(106,32,143,25,'DC9036'),(143,25,153,16,GILT),(153,16,156,7,BRASS)]:
        rod((x,y,z1),(x,y,z2),r1,col,16,r2=r2)
    ring((x,y,106),32,2,GILT,'z',16,4)
    ball((x,y,84),11,WALNUT)
    rod((x,y,82),(x-3,y-2,43),2.7,GILT)
    rod((x-3,y-2,26),(x-3,y-2,48),7,'C04729',8,r2=3)
    for d in (-1,1):
        vine((x+105*d,298,222),(x+82*d,317,126),14,12,14,True)
        vine((x+105*d,295,222),(x+45*d,295,246),15,9,11)


def bridge():
    group('Bridge')
    count=21
    spacing=430/count
    for i in range(count):
        x=(i-10)*spacing
        tilt=x*.075
        z=walk_z(x)
        col=R.choice(['B67548','CA8853','BA7C4B','CF9358','BB7747'])
        box((x,0,z-6),(spacing-1,214+R.uniform(-4,4),12),col,(0,tilt,0))
        # Broken woodgrain and metal fasteners.
        for j in range(4):
            dx=R.uniform(-8,8)
            box((x+dx,R.uniform(-78,78),z+.21-tilt*pi*dx/180),
                (R.uniform(.65,1.65),R.uniform(12,38),.27),
                tint(col,R.choice([.79,1.18])),(0,tilt,0))
        for d in (-1,1):
            rod((x,d*82,z),(x,d*82,z+1),1.7,WALNUT,5)
    for side in (-1,1):
        y=side*98
        for i in range(8):
            a=-215+i*53.75
            b=a+53.75
            beam((a,y,walk_z(a)-20),(b,y,walk_z(b)-20),22,21,WALNUT)
            beam((a,y,walk_z(a)-11),(b,y,walk_z(b)-11),25,5,HONEY)
        # Keep the center unobstructed from the player's point of view.
        stops=[-205,-115,0,115,205] if side==1 else [-205,-115,115,205]
        h=64 if side==1 else 43
        last=None
        for x in stops:
            z=walk_z(x)
            box((x,y,z+h*.5-15),(17,18,h+44),CEDAR)
            for lift in (-16,h-7):
                box((x,y,z+lift),(20,21,7),BARK)
            box((x,y,z+h+7),(23,23,7),BRASS)
            box((x,y,z+h+12),(20,21,4),HONEY)
            if abs(x)==205 and side==1:
                lamp((x,y,z+h+33),1.15)
            else:
                rod((x,y,z+h+14),(x,y,z+h+21),12,GILT,4,r2=3)
            if last is not None and x-last<140:
                start=(last,y,walk_z(last)+h)
                end=(x,y,z+h)
                beam(start,end,12,10,BARK)
                beam(off(start,dz=5),off(end,dz=5),13,3,HONEY)
                for j in range(1,4):
                    t=j/4
                    xx=last*(1-t)+x*t
                    beam((xx,y,walk_z(xx)-3),(xx+2,y,start[2]*(1-t)+end[2]*t),6,6,CEDAR)
                if (x==0 or (side<0 and abs(x)>90)):
                    vine(off(start,dy=-9,dz=7),off(end,dy=-9,dz=7),21,14,10)
            elif last is not None:
                prev=(last,y,walk_z(last)+h-10)
                for j in range(1,13):
                    t=j/12
                    p=(last*(1-t)+x*t,y,walk_z(last)+h-10-18*sin(pi*t))
                    rod(prev,p,2.4,'D6975B',5)
                    prev=p
            last=x
        for d in (-1,1):
            box((d*193,y,-29),(34,36,65),BARK)
            box((d*193,y,-31),(40,41,8),IRON)


def verges():
    group('Fence')
    for d in (-1,1):
        prev=None
        for i in range(4):
            x=d*(453+87*i)
            y=-170+14*sin(i*1.3+d)
            p=(x,y,R.uniform(39,59))
            beam((x,y,-6),p,13,12,CEDAR)
            box(p,(15,14,5),HONEY)
            if prev:
                beam(off(prev,dy=-6,dz=-11),off(p,dy=-6,dz=-11),8,14,HONEY)
                if i==2:
                    vine(off(prev,dy=-12,dz=-6),off(p,dy=-12,dz=-6),14,10,11,True)
                elif i==3:
                    beam(off(prev,dy=-7,dz=-22),(x,y-7,3),6,9,BARK)
            prev=p
    group('Wayfinder')
    x,y=-316,-155
    box((x,y,48),(11,11,99),BARK,(0,-3,0))
    box((x-3,y-6,74),(81,8,31),CEDAR)
    box((x-3,y-11,74),(75,3,25),PINE)
    envelope((x-15,y-15,74),.58)
    box((x+13,y-15,74),(19,3,4),GILT)
    tri((x+21,y-17,66),(x+31,y-17,74),(x+21,y-17,82),GILT)
    lamp((x-4,y,112),.86)
    vine((x-39,y-15,92),(x-23,y-14,51),13,6,7)
