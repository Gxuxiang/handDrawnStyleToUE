"""Wide valley with two new biomes and an unobstructed play corridor."""
import random
from artkit import *
import flora,land,kitten
rng=random.Random(63)
u=rng.uniform
pick=rng.choice
def flowers(x,y,sun):
    color=pick(['ffc53d','ffe361','ffad28']) if sun else pick(['a480ff','797ee3','c596f5','7778c6'])
    for i in range(7):
        a,b=x+u(-48,48),y+u(-26,26)
        h=u(43,92) if sun else u(24,52)
        p=(a,b,0)
        tip=(a+u(-9,10),b,h)
        tri((a-2,b,0),(a+2,b,0),tip,'458149',[0,0,.78])
        if sun:
            for j in range(9):
                t=j*2*pi/9
                v=(cos(t)*14,sin(t)*7,sin(t)*12)
                k=(-sin(t)*5,cos(t)*2.5,cos(t)*4.5)
                q=add(tip,mul(v,.75))
                quad(tip,add(q,k),add(tip,v),sub(q,k),color,.79)
            ball(add(tip,(0,-2,1)),(7,4,7),'874320',7,4,.79)
        else:
            for j in range(4):
                q=add(tip,((-1)**j*2,0,-j*6))
                ball(q,(4.5,4,6),color if j else 'dac1ff',6,4,.72)
def mill():
    group('WindHouse')
    x,y=2460,709
    rod((x,y,0),(x,y,322),145,'f8d8a5',14,r2=90)
    rod((x,y,0),(x,y,36),150,'ae7250',14,r2=146)
    for z,r in [(140,128),(157,126),(312,103)]:
        rod((x,y,z),(x,y,z+11),r,'794441',14)
    rod((x,y,321),(x,y,459),145,'b84c31',16,r2=9)
    ring((x,y,326),135,10,'733537',n=18)
    ball((x,y,460),13,'ebad33')
    for a in [-.8,0,.8]:
        p=(x+sin(a)*132,y-cos(a)*132,85)
        box(p,(42,10,70),'633836',(0,0,a*57))
        box(add(p,(0,-5,0)),(27,13,49),'!ffd588',(0,0,a*57))
    group('WindBlades')
    for j in range(4):
        a=j*pi/2+.32
        def to(r,w,d=0):return (r*cos(a)-w*sin(a),d,w*cos(a)+r*sin(a))
        beam(to(0,0),to(226,0),11,12,'784030')
        for i in range(7):
            t=49+24*i
            quad(to(t,0),to(t+23,0),to(t+23,51),to(t,49),'ffdda0' if i%2 else 'f8be72')
            beam(to(t,0,-3),to(t,52,-3),4,5,'975238')
        beam(to(49,49),to(218,52),4,5,'754734')
    ball((0,0,0),25,'b55332')
    ball((0,-20,0),14,'fbb44c')
def picnic():
    group('Picnic')
    for dx in range(10):
        for dy in range(6):
            box((-2450+dx*27,433+dy*28,1.5),(27.3,28.3,2.5),['ec6250','ffce99','ffce99','fff1c3'][(dx%2)*2+dy%2])
    for a in [-2470,-2110]:
        rod((a,608,0),(a,608,218),5,'7c4c38',8)
        ball((a,608,223),8,'fec248')
    for i in range(13):
        x=-2470+360*i/13
        h=215-59*sin(pi*i/13)
        z=215-59*sin(pi*(i+1)/13)
        rod((x,608,h),(x+28,608,z),1.8,'573a38',5)
        tri((x,607,h),(x+26,607,z),(x+16,607,(h+z)/2-38),['ec6155','ffc04b','66c9c2','fff299'][i%4])
    for a,b in [(-2403,473),(-2240,520)]:
        ball((a,b,31),(42,36,28),'bb6c3e')
        ring((a,b,42),38,4,'f0c067','z')
        ring((a,b,51),31,3,'a7693c')
        for _ in range(10):ball((a+u(-24,24),b+u(-14,14),u(53,63)),10,pick(['d94a3b','e2632f','bbd453']),7,5)
def plant():
    flora.rng.seed(257)
    for side in [-1,1]:
        for block in range(4):
            key=('East' if side==1 else 'West')+str(block)
            group('Trees'+key)
            start=side*(430+block*1030)
            for j in range(9):
                x=start+side*(j*112+u(-56,56))
                y=u(701,1125)
                if abs(x-2460)<370 or abs(x+2280)<275:y+=445
                flora.tree(x,y,u(256,453),j%3==1,pick([0,1,2]))
            for j in range(7):
                x=start+side*(j*149+u(-41,42))
                flora.tree(x,u(-1480,-1200),u(238,340),j%4==1,j%3)
            for j in range(18):
                x=start+side*u(-80,967)
                y=pick([-1,1])*u(536,830)
                if abs(x-2460)<250 or abs(x+2280)<231:continue
                r=u(44,91)
                for off,m in [(0,1),(.8,.62),(-.9,.58)]:
                    flora.foliage(x+r*off,y,r*.41*m,r*m,r*m*.86,r*m*.78,1,(x,y,r*.38,r*1.45,r,r*.8),small=True)
            group('Grass'+key)
            for i in range(148):
                x=start+side*u(-190,875)
                y=u(-998,1100)
                if i%3==1:y=path(x)+pick([-1,1])*u(99,188)
                for j in range(4):
                    a,b=x+u(-48,48),y+u(-36,36)
                    if flora.clearance(a,b):flora.tuft(a,b,u(.48,1.15))
            for j in range(24):
                x=start+side*u(-100,927)
                y=path(x)+pick([-1,1])*u(99,477)
                color=pick(['fffbe2','ffe687','ffb28a'])
                for i in range(6):
                    a,b=x+u(-33,33),y+u(-18,18)
                    if flora.clearance(a,b):flora.daisy(a,b,u(.61,1.17),color)
            if block>0:
                for _ in range(29):
                    x=start+side*u(-250,960)
                    y=pick([-1,1])*u(482,731)
                    if abs(x+2300)<216 and y>0:continue
                    flowers(x,y,side>0)
            group('PaintProps')
            for i in range(6):
                x=start+side*u(0,925)
                y=pick([-810,801])+u(-55,55)
                ball((x,y,11),(66,53,41),'928284',8,5)
                ball((x,y,39),(53,49,17),'899841',8,5)
    group('TreesGate')
    for x,y,h,t in [(-764,427,366,0),(-325,542,252,1),(-246,531,307,1),(855,435,368,1),(1022,555,314,0),
                    (-3450,112,415,0),(-3425,-268,336,1),(3443,-272,338,1),(3488,260,400,0)]:
        flora.tree(x,y,h,t,0)
    for side in [-1,1]:
        for i in range(14):
            x=side*3460
            y=-705+110*i
            group('PaintProps')
            rod((x,y,0),(x,y,94),9,'a26440',7)
            beam((x,y,61),(x,y+110,57),11,13,'b5774c')
    flora.contact_field('T_TrailRoots',10)
if __name__=='__main__':
    land.build(4900)
    kitten.build()
    mill()
    picnic()
    plant()
    export('TrailArt')
