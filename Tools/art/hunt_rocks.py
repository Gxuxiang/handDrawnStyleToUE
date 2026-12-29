"""Boulder placements in Unreal world XY, reused for the footprint tests."""
ROCKS=[(-278,-456,63),(206,-846,58),(-305,-1510,69),(302,-1980,57),
       (-289,-2290,62),(176,-2960,72),(-292,593,66),(250,1070,58),
       (300,1690,70),(-287,2060,65),(-206,2780,79)]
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
    export('TrailArt')
