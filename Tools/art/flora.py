"""Meadow planting plan. All coordinates and canopy diameters in centimeters."""
import random
from math import pi, sin, cos, sqrt

from artkit import add, mul, unit, quad, tri, rod, tint, path, river, group


rng = random.Random(611)
pick, u = rng.choice, rng.uniform
paint = random.Random(445)
shades = []

def foliage(x, y, z, rx, ry, rz, pal, crown, taper=0, small=False):
    """A closed core with a fringe of irregular masked gouache dabs.
    RGB store light across the whole crown, pigment family, and snow facing.
    """
    n, m = (9, 6) if small else (12, 10)
    cx, cy, cz, sx, sy, sz = crown
    phase = paint.uniform(0,6)
    def sample(a,t):
        radial=sqrt(max(0,1-t*t))
        r=radial*(1-.69*taper*t)*(1+.077*sin(3*a+6*t+phase)+.057*cos(5*a+phase-4*t))
        p=(x+rx*(r*cos(a)+.09*t*t), y+ry*r*sin(a), z+rz*t)
        normal=unit((radial*cos(a), radial*sin(a), t+.33*taper))
        # Lobe boundaries share most of their light with their parent tree.
        light=.59+.31*(p[0]-cx)/sx+.36*(p[2]-cz)/sz+.14*(p[1]-cy)/sy
        local=.22*normal[0]+.08*normal[1]+.27*normal[2]
        value=.72*light+.28*.39+.47*local+.045*sin(phase)
        if taper:value+=.038+.108*normal[0]
        if small:value-=.103
        w=(.17 if small else .39)+.12*(p[2]-cz)/sz
        return p,normal,value,w
    def color(v,f):
        return '%02x%02x%02x'%(max(0,min(255,round(255*v))),
                204 if small else 140 if taper else 40+pal*24, int(255*min(1,max(0,.5+.5*f))))
    last=None
    for j in range(m+1):
        row=[sample(i*2*pi/n+phase,sin(pi*(j/m-.5))) for i in range(n)]
        if last:
            for i in range(n):
                P,N,C,W=zip(last[i-1],last[i],row[i],row[i-1])
                quad(*P,[color(v,f[2]) for v,f in zip(C,N)],W,N)
        last=row
    # Concentrate marks on the visible contour. Carry the same lighting onto
    # the cards, including the areas that overlap the adjoining lobe.
    rand=paint.uniform
    area=rx*rz
    count=int(42+area*.023)
    for i in range(count):
        a,t=rand(0,2*pi),rand(-.99,.99)
        p,N,v,w=sample(a,t)
        facing=-.844*N[1]+.536*N[2]
        if facing<-.32 or (facing>.52 and paint.random()<.44):continue
        d=rand(7,15)*(.83 if small else 1)
        p=add(p,mul(N,rand(.02,.34)*d))
        angle=rand(-.7,.56)+(.72 if taper else .25)
        def axis(a,r):
            return (r*cos(a),r*.536*sin(a),r*.844*sin(a))
        h=axis(angle,d*(1.62 if i%4==0 else 1.22))
        k=axis(angle+1.571,d*rand(.32,.51) if i%4==0 else d*rand(.48,.94))
        corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
        pts=[add(p,add(mul(h,i),mul(k,j))) for i,j in corners]
        quad(*pts,color(v+rand(-.085,.10),N[2]),w+rand(.02,.13),[(i,j,2) for i,j in corners])

def tree(x, y, height, thin, pal):
    shades.append((x,y,height*.152,height*.134,.85))
    bark = pick(['80503a','744b35','784838','78503d'])
    sway = u(-.04,.05)*height
    width = height*(.044 if thin else .056)
    foot, fork, top = (x,y,-2), (x+sway,y,height*.28), (x+.4*sway,y,height*.65)
    rod(foot,fork,width,bark,n=8,r2=width*.57)
    rod(fork,top,width*.62,tint(bark,1.18),n=7,r2=width*.26)
    for i in range(5):
        a = i*2*pi/5+.3
        rod((x,y,width*1.35),(x+2*width*cos(a),y+2*width*sin(a),0),
            width*.62,tint(bark,u(.84,1.08)),n=4,r2=width*.09)
    if thin:
        for a in (-1,1):
            rod(fork,(x+a*height*.115,y,height*.52),width*.34,bark,5,r2=3)
        crown=(x,y,height*.59,height*.19,height*.18,height*.46)
        foliage(x,y,.605*height,height*.157,height*.16,.409*height,pal,crown,1)
    else:
        for dx,dy,dz,size in ((-.23,0,.57,.19),(.19,.01,.65,.23),(.01,.03,.79,.21),
                              (-.12,-.125,.66,.17),(.085,-.11,.55,.15)):
            branch = (x+dx*height,y+dy*height,dz*height)
            rod(fork,branch,width*.52,tint(bark,1.07),n=6,r2=width*.25)
            r = height*size
            crown=(x,y,height*.676,height*.431,height*.29,height*.34)
            foliage(*branch,r*1.24,r,r*.93,pal,crown)


def plantings():
    # Give each shore its own skyline. Keep the cultivated inner bank open.
    grove = [
        (-725,302,339,0,0),(-641,726,301,1,1),(-545,791,330,1,1),
        (-248,465,259,1,1),(-322,518,219,1,1),(-182,574,307,1,1),(-315,893,340,0,0),(-785,714,416,0,2),
        (731,462,405,1,1),(791,369,364,1,1),(883,455,392,0,2),
        (299,658,396,1,1),(429,790,376,0,2),(695,768,433,0,0),
        (-982,344,457,0,2),(-1142,480,380,1,1),(-1219,322,328,1,1),
        (1103,323,430,0,0),(1215,323,323,1,1),(1033,595,368,1,1),
        (-770,-941,302,0,0),(-893,-812,314,1,1),(-630,-938,365,1,1),
        (758,-803,365,0,1),(885,-650,335,1,0),(667,-964,369,1,1),
        (-385,-1150,281,0,0),(315,-1154,278,0,1),
    ]
    for s in (-1,1):
        for y in (-1090,850):
            for i in range(6):
                grove.append((s*(510+195*i),y+u(-60,110),u(311,432),i%3==2,pick([0,1,2])))
        for y in (-682,-344,390,618):
            grove.append((s*u(1290,1490),y,u(338,451),int(y>500),0))
    for x,y,h,thin,pal in grove:
        group('Trees'+('East' if x>0 else 'West')+('North' if y>0 else 'South'))
        tree(x,y,h,thin,pal)
    beds = [(-578,232,49),(-711,189,74),(-782,261,65),(-275,399,37),
            (-349,467,46),(-315,-418,52),(-514,-252,64),(-574,-346,49),
            (-250,-612,62),(-460,-687,72),(-689,-554,88),(-817,-246,67),
            (323,218,41),(766,203,52),(806,297,74),(844,176,51),
            (261,-384,54),(398,-278,44),(584,-249,73),(678,-316,69),
            (491,-616,73),(583,-613,58),(774,-456,89),(277,701,56)]
    for s in (-1,1):
        for y in (-871,-648,-470,-285,223,478,661,887,1120):
            for i in range(2):
                beds.append((s*u(900,1450),y+u(-60,60),u(42,88)))
        for i in range(5):
            y = 785+i*96
            cx,w = river(y)
            beds.append((cx+s*(w+u(57,90)),y,u(47,65)))
    for x,y,r in beds:
        group('TreesShrubs'+('East' if x>0 else 'West'))
        shades.append((x,y-r*.11,r*1.52,r*1.05,.87))
        pal=pick([0,1,2,2])
        for dx,dy,s in [(0,0,1),(-.8,-.2,.62),(.7,-.34,.71)]:
            foliage(x+dx*r,y+dy*r,r*.37*s,r*s,r*s*.95,r*s*.68,pal,(x,y,r*.38,r*1.45,r,r*.78),small=True)


def clearance(x,y):
    cx,w = river(y)
    bank = abs(x-cx)-w
    margin = abs(y-path(x))-90
    if bank < 7 or margin < -19 or (abs(x)<235 and abs(y)<120):
        return 0
    if (abs(x-465)<203 and 235<y<603) or (abs(x+425)<132 and 250<y<450):
        return 0
    if y>0 and ((abs(x-465)<62 and y<290) or (abs(x+425)<64 and y<352)):
        return 0
    return min(bank*1.4,max(margin,1))


def stroke(a,b,h,reaching,breadth,tip,base,depth,weight):
    """A tapered stroke with a wide shoulder and a bent spine."""
    curl=paint.uniform(-.18,.18)*h
    peak=paint.uniform(.30,.61)
    def joint(t):
        x=a+reaching*(.38*t+.62*t*t)+curl*4*t*(1-t)
        z=-.8+t*(h+.8)+.11*h*sin(t*pi)
        y=b+depth*t
        return x,y,z
    rows=[]
    for t,r in ((0,.48),(peak,1.),(.78,.43)):
        pos=joint(t)
        across=(r*breadth,r*depth*.156,-r*breadth*reaching/h*.42)
        rows.append((add(pos,mul(across,-1)),add(pos,across),t*weight))
    (a0,b0,w0),(a1,b1,w1),(a2,b2,w2)=rows
    middle=tint(tip,.81)
    quad(a0,b0,b1,a1,[base,base,middle,middle],[0,0,w1,w1])
    quad(a1,b1,b2,a2,[middle,middle,tip,tip],[w1,w1,w2,w2])
    tri(a2,b2,joint(1),[tip,tip,tint(tip,1.09)],[w2,w2,weight])


def tuft(x,y,scale):
    # Alternate low, wide fans and clusters of long hooked blades.
    wide=10*scale
    height=u(15,31)*scale
    lean=u(-.32,.43)
    tone=.46+.17*sin(x/63+y/80)+.15*cos(y/34)
    root=pick(('566334','556937','526439','556944'))
    greens=['516538','647837','889c47','aabd47','c1d45c','dce573']
    shades.append((x,y,25*scale,19*scale,.235))
    for i in range(4):
        d=(i-1.5)*.66
        h=height*(u(.87,1.26)-abs(d)*.31)
        a=x+d*wide
        b=y+u(-.5,.5)*wide
        depth=u(-.24,.42)*height
        col=greens[max(0,min(5,int(tone*5.6+u(-1.22,1.25))))]
        stroke(a,b,h,height*(lean+d*.59),wide*paint.uniform(.249,.452),col,root,depth,min(.99,h/29.))


def daisy(x,y,s,shade):
    h = 18*s
    w = min(.85,.48*s)
    p = (x+u(-.5,.5)*h,y+u(-3,3),h)
    tri((x-.92,y,0),(x+.92,y,0),p,'62763b',[0,0,w])
    for i in range(5):
        a = i*2*pi/5+.25
        v = (cos(a),sin(a)*.80,sin(a)*.60)
        n = (-sin(a),cos(a)*.80,cos(a)*.60)
        d = add(p,mul(v,s*4.9))
        base = add(p,mul(v,.82*s))
        quad(base,add(d,mul(n,-s*1.67)),add(d,mul(v,s*1.55)),add(d,mul(n,s*1.67)),shade,w)
    center = add(p,(0,-.42,.71))
    quad(*(add(center,(2.33*s*cos(a),1.95*s*sin(a),1.42*s*sin(a)))
           for a in (0,pi/2,pi,1.5*pi)), 'ffba41',w)


def fern(x,y,s):
    for i in range(7):
        a = 2*pi*i/7
        high = u(.4,1)
        tip = (cos(a)*(1.48-high),sin(a)*(1.48-high),high)
        across = (-sin(a),cos(a),0)
        p = (x,y,0)
        col = pick(['609044','739447','88a23e','597944','b1bc49'])
        for j in range(3):
            t = j/3
            f = lambda h: add(p,add(mul(tip,s*h),(0,0,s*.31*sin(h*pi))))
            side = mul(across,s*.139*(1-.56*t))
            quad(f(t),add(f(t+.13),mul(side,-1)),f(t+.42),add(f(t+.14),side),
                 tint(col,.69+.18*j),[t*.64,(t+.13)*.64,(t+.42)*.64,(t+.14)*.64])


def meadow():
    for s in (-1,1):
        side='East' if s>0 else 'West'
        group('Grass'+side)
        for _ in range(884):
            x=s*u(120,1450)
            y=u(-1230,1350)
            i=rng.random()
            if i<.20:
                y=path(x)+pick([-1,1])*u(94,208)
            elif i<.37:
                cx,w=river(y)
                x=cx+s*(w+u(4,68))
            for _ in range(rng.randint(2,6)):
                a,b=x+u(-41,41),y+u(-28,28)
                free=clearance(a,b)
                if free:
                    tuft(a,b,u(.50,1.18)*(.54 if free<16 else 1))
        group('GrassFlowers'+side)
        for _ in range(62):
            x=s*u(215,1300)
            y=u(-940,1002)
            if rng.random()<.39:
                y=path(x)+pick([-1,1])*u(82,192)
            shade = pick(['fffcec','fff7d4','fffcec','ffe280','ff9874','fffcef','ff8e7e'])
            for _ in range(rng.randint(3,9)):
                a,b=x+u(-42,42),y+u(-27,27)
                if clearance(a,b):
                    daisy(a,b,u(.47,1.02),shade)
        for _ in range(83):
            y=u(-940,1050)
            cx,w=river(y)
            x=pick((s*u(236,1210),cx+s*(w+u(23,64))))
            if clearance(x,y)>10:
                fern(x,y,u(19,40))


def build():
    rng.seed(611)
    paint.seed(445)
    shades.clear()
    plantings()
    meadow()
    for x,y in [(-603,156),(-440,116),(-346,156),(-252,203),(-287,-146),
                (-338,-216),(-532,-192),(358,134),(530,154),(686,110),(289,-155),
                (535,-128),(624,-177),(851,108),(-830,115),(-715,154),(-725,-238)]:
        group('Grass'+('West' if x<0 else 'East'))
        for _ in range(10):
            a,b=x+u(-39,39),y+u(-19,19)
            if clearance(a,b)>4:tuft(a,b,u(.87,1.44))
    # A warm patch of seed heads catches the light beyond the belfry.
    group('GrassWest')
    for j in range(890):
        x,y=u(-681,-331),u(468,982)
        if (x+497)**2/142**2+(y-733)**2/241**2+u(-.19,.19)>1:continue
        z=u(29,57)+6*sin(x*.07)+6*sin(y*.13)
        for i in range(3):
            a,b=x+u(-8,8),y+u(-6,6)
            h=z*u(.7,1.12)
            q=(a+u(-5,19),b+2,h)
            stroke(a,b,h,q[0]-a,4.2,'ffbf54','827831',2,.92)
            if i==1:
                quad(q,add(q,(0,0,10)),add(q,(7,0,18)),add(q,(6,0,9)),'ffdf79',[.92,.95,.99,.95])
    # Soft contact around exposed posts and the two sides of each bridgehead.
    shades.extend([(675,151,32,27,.8),(-425,300,114,63,.37),(-317,-124,24,26,.57)])
    for x in (-193,193):
        for y in (-99,99):
            shades.append((x,y,27,28,.78))
    contact_field()


def contact_field(name="T_Planting",cm=4):
    """Bake a linear scalar field of planting density in art coordinates."""
    from pathlib import Path
    import numpy as np
    from PIL import Image
    field=np.zeros((1024,1024),dtype=np.float32)
    for x,y,rx,ry,v in shades:
        x,y=x/cm+512,y/cm+512
        rx,ry=rx/cm,ry/cm
        l,r,t,b=int(x-2*rx),int(x+2*rx+1),int(y-2*ry),int(y+2*ry+1)
        yy,xx=np.ogrid[t:b,l:r]
        cover=v*np.exp(-1.43*(((xx-x)/rx)**2+((yy-y)/ry)**2))
        a=field[t:b,l:r]
        a[:]=1-(1-a)*(1-cover)
    out=Path(__file__).resolve().parent/(name+'.png')
    Image.fromarray(np.uint8(np.minimum(1,field)*255)).convert('RGB').save(out)
