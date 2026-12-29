"""Boulder placements in Unreal world XY, reused for the footprint tests."""
ROCKS=[(-278,-456,63),(206,-846,58),(-305,-1510,69),(302,-1980,57),
       (-289,-2290,62),(176,-2960,72),(-292,593,66),(250,1070,58),
       (300,1690,70),(-287,2060,65),(-206,2780,79)]
# World X, Y, top Z and radius in cm. Each route is ordered from low to high.
COURSES=[[],[],[(125,-2420,100,94)],
         [(-120,-2090,100,93),(-120,-1840,200,90)],
         [(32,900,100,94),(32,1150,200,90),(32,1400,300,86)],
         [(38,2060,100,94),(38,2310,200,90),(38,2560,300,86),(38,2810,400,82)]]
STUMPS=[p for route in COURSES for p in route]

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
    # Scalloped bark, exposed roots, split grain, hanging ivy and a cream paw inlay.
    for y,x,z,s in STUMPS:
        def radial(a,d,h):return (x+d*cos(a),y+d*sin(a),h)
        rod((x,y,-6),(x,y,z-4),s*.98,'74433a',18,s*.96)
        for i in range(16):
            a=i*pi/8
            shade=r.choice(['91523d','995336','814434','a65c38','824433'])
            rod(radial(a,s*.89,0),radial(a,s*.89,z-6),s*.18,shade,6,s*.12)
            if i%2:
                rod(radial(a,s*.86,47),radial(a,s*1.26,1),16,shade,6,7)
            for j in range(z//90):
                h=r.uniform(9,z-33)
                rod(radial(a,s*(1.07-.06*h/z),h),radial(a+.035,s*1.01,min(z-8,h+55)),2.8,'693737',4,.6)
        rod((x,y,z-11),(x,y,z-2),s*1.01,'713334',24,s)
        rod((x,y,z-2),(x,y,z),s*.92,'f1b261',24)
        for k in (.55,.77,.91):
            ring((x+3-k*3,y,z),s*k,1.55,'bc7040' if k<.9 else 'ffe194','z',24,4)
        for a in (0.33,2.8,4.2):
            rod(radial(a,s*.9,z+.5),radial(a+.035,s*.63,z+.5),2.4,'834632',5,.2)
        for u,v,w,h in [(0,-11,21,16),(-22,8,6,9),(22,8,6,9),(-8,20,6,10),(8,20,6,10)]:
            ball((x+u,y+v,z+1),(w+3,h+3,1.45),'934e33',10,4)
            ball((x+u,y+v,z+2),(w,h,1.35),'fff0ae',10,4)
        for a in (-2.54,-.55,1.83):
            for j in range(8):
                b=a+r.uniform(-.32,.32)
                ball(radial(b,s,z-r.uniform(5,17)),(17,14,11),r.choice(['899339','b8b53f','73873e']),7,4)
            for k in range(3):
                b=a+k*.16
                for j in range(r.randint(3,8)):
                    h=z-16-j*10
                    if h<6:break
                    q=radial(b+.04*sin(j),s+6,h)
                    rod(q,add(q,(0,0,-11)),1.6,'56662f',4)
                    ball(add(q,((-1)**j*6,0,0)),(9,6,8),r.choice(['a8bd54','7c9937','cad55a']),5,3)
                ball(radial(b,s+13,z-6),(4,5,5),'ffdb76',6,3)
    export('TrailArt')
