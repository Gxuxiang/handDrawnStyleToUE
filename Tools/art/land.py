from artkit import *
from random import Random

def build(reach=2600):
    rng=Random(464)
    def bank(y,s,dx=0,z=0):
        c,r=river(y)
        return c+(r+dx)*s,y,z
    for s in [-1,1]:
        for y in range(-2000,2000,10):
            def ribbon(name,a,b,z1,z2,col):
                group(name)
                corners=[bank(y,s,a,z1),bank(y,s,b,z2),bank(y+10,s,b,z2),bank(y+10,s,a,z1)]
                if s<0:corners.reverse()
                quad(*corners,col)
            ribbon('Meadow',0,reach,0,0,'FFFFFF')
            ribbon('Earth',-6,0,-5,0,'af915e')
            ribbon('Earth',-8,-6,-17,-5,'916247')
            ribbon('Earth',-15,-8,-36,-17,'765044')
        group('RiverStones')
        for i in range(38):
            y=rng.uniform(-1450,1450)
            if abs(y)<115:continue
            size=rng.uniform(10,34)
            pos=bank(y,s,rng.uniform(-24,7),rng.uniform(-21,-10))
            col=rng.choice(['92847c','b19783','a5957c','c1a583','958580','938b80'])
            ball(pos,(size,size*1.3,size*.8),col,8,4)
            ball(add(pos,(-s*size,18,-5)),(size*.6,size*.55,size*.55),tint(col,.9),7,4)
            if rng.random()<.5:
                ball(add(pos,(0,0,.56*size)),(size*.73,size*.83,size*.33),'8c9849',8,4)
        group('Reeds')
        for i in range(38):
            y=rng.uniform(-1300,1300)
            if abs(y)<145:continue
            for j in range(rng.randint(4,11)):
                p=bank(y+rng.uniform(-16,16),s,rng.uniform(-30,0),-27)
                h=rng.uniform(28,73)
                q=add(p,(rng.uniform(-16,16),rng.uniform(-8,8),h))
                tri(add(p,(-4,0,0)),add(p,(4,0,0)),q,rng.choice(['9baa49','789542','54723b','b8c353']),[0,0,.7])
                if j<2:
                    rod(p,q,1.1,'706639',5)
                    rod(q,add(q,(0,0,11)),2.6,'a5552c',6)
    group('Stream')
    quad((-1000,-2000,-21),(1000,-2000,-21),(1000,2000,-21),(-1000,2000,-21),'ffffff')
    group('Pebbles')
    for i in range(245):
        x=rng.uniform(-1700,1700)
        if abs(x)<218:continue
        y=path(x)+rng.choice([-1,1])*rng.uniform(51,105)
        size=rng.uniform(1,7)
        ball((x,y,-.5),(size,size*.8,size*.38),rng.choice(['cfac75','b58d5e','ecc787','ffe0ac']),5,3)
    group('SunSeeds')
    for i in range(160):
        pos=rng.uniform(-1350,1350),rng.uniform(-1200,1350),rng.uniform(25,220)
        ball(pos,rng.uniform(.75,2.75),'!ffe18b',5,3)
    group('FirstSnow')
    for i in range(1350):
        p=rng.uniform(-1360,1360),rng.uniform(-1700,1200),0
        r=rng.uniform(.8,3.5)
        # Each flake has a shared phase across its vertices.
        w=rng.random()
        quad(add(p,(-r,0,0)),add(p,(0,-r*.53,r*.85)),add(p,(r,0,0)),add(p,(0,r*.53,-r*.85)),'effaff',w)

if __name__=='__main__':
    import courier
    build()
    courier.build()
    export()
