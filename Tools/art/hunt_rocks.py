"""Boulder placements in Unreal world XY, reused for the footprint tests."""
ROCKS=[(-278,-456,63),(302,-846,65),(-305,-1510,69),(302,-1980,57),
       (-289,-2290,62),(74,-2960,72),(-292,593,66),(250,1070,58),
       (300,1690,70),(-287,2060,65),(-206,2780,79)]
# Rail across the picnic garden. Only the break between the two gateposts is open.
ORCHARD=[(192,-2450,-2170,116),(192,-3030,-2780,112)]

if __name__=='__main__':
    from artkit import *
    import random
    r=random.Random(24)
    group('HuntRocks')
    for y,x,s in ROCKS:
        stone=r.choice(['86737a','967c78','857b7c'])
        ball((x,y,23),(s,s*.91,s*.86),stone,9,5)
        ball((x-10,y+3,23+s*.65),(.74*s,.71*s,.29*s),'909849',10,5)
        ball((x+.65*s,y-.41*s,12),(s*.47,s*.49,s*.56),'ad9180',7,4)
        for i in range(6):
            a=r.uniform(-2.7,.8)
            q=(x+cos(a)*s*.94,y+sin(a)*s*.94,7)
            ball(q,(17,13,10),'70764e',6,3)
            tip=add(q,(r.uniform(-8,9),2,r.uniform(15,35)))
            rod(q,tip,1.6,'73873a',4)
            ball(tip,(5,4,5),'ffc768',6,4)
    # Old chestnut paling at the picnic meadow, with honey-coloured cap rails.
    for y,left,right,h in ORCHARD:
        wood=['934a35','ac6040','9b5539','874334','995239']
        for i in range(4):
            x=left+(right-left)*i/3
            lean=r.uniform(-4,4)
            beam((x+lean,y,0),(x,y,h+4),19,21,wood[i])
            box((x,y,h+4),(23,22,6),'e99c5d',(0,lean,0))
            box((x,y,h+8),(18,16,4),'d58a4c',(0,lean,0))
            for z in (39,88):
                ball((x,y-13,z),(3,2.8,3),'67413b',5,3)
            if i==3:break
            x1=left+(right-left)*(i+1)/3
            beam((x,y,h-9),(x1,y,h-9),20,16,wood[i+1])
            beam((x,y,h-2),(x1,y,h-2),22,4,'edac63')
            beam((x,y+2,44),(x1,y+2,38),11,14,wood[(i+2)%5])
            if i!=1:beam((x,y+8,39),(x1,y+8,h-8),10,10,'92543c')
            if i!=0:
                last=(x,y-13,h-8)
                for j in range(1,19):
                    a=j/18
                    b=(x+(x1-x)*a,y-14,h-8-26*sin(pi*a))
                    rod(last,b,1.5,'596334',4)
                    last=b
                    if j%2:
                        ball(add(b,(3,-2,-6)),(8,5,10),r.choice(['b2b650','7c9548','91a538']),5,3)
                    if j%5==1:ball(add(b,(-4,-6,-9)),4,'ffcb78',6,3)
        for k in range(17):
            x=r.uniform(left,right)
            a=(x,y+r.uniform(-26,-9),6)
            ball(a,(r.uniform(12,26),14,r.uniform(9,21)),r.choice(['7d843c','8a9c46','99aa53']),7,4)
            stem=add(a,(r.uniform(-6,6),0,r.uniform(15,39)))
            rod(a,stem,1.3,'617335',4)
            for j in range(5):
                ball(add(stem,(4*sin(1.256*j),0,4*cos(1.256*j))),(3,2,3),'ffe6b0',5,3)
            ball(add(stem,(0,-2,0)),2.8,'ef9255',5,3)
    export('TrailArt')
