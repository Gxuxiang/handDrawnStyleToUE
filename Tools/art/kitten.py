"""Marmalade, a little striped courier cat. Local forward is -Y."""
from artkit import *
ginger='ed913f'
peach='ffb14d'
white='fff2c9'
black='37232a'
umber='aa4a29'
jade='147377'

def ear(s):
    pts=[(s*11,-26,88),(s*40,-21,80),(s*36,-19,112),(s*23,0,83)]
    for a,b,c in [(0,1,2),(2,1,3),(2,3,0),(0,3,1)]:
        tri(pts[a],pts[b],pts[c],peach)
    tri((s*17,-27,90),(s*36,-24,87),(s*34,-22,105),'f28072')

def cat():
    group('CatHead')
    ball((0,-22,71),(40,34,31),ginger,24,16)
    ball((0,-29,62),(36,30,21),white,22,13)
    for s in (-1,1):
        ear(s)
        # Cheeks, bright pupils, tiny glints and a pair of delicate whiskers.
        ball((s*16,-53,75),(6.45,4.2,8.1),black,15,10)
        ball((s*16-1,-56.9,78),(2.36,1.3,2.7),'!fffad9',9,7)
        ball((s*17.5,-56.7,72),(1.2,.8,1),'72bc99',8,5)
        ball((s*25,-49,66),(5,3,2.75),'ff9985')
        ball((s*8,-54,65),(11,6,7),white,15,10)
        for i in (-1,1):
            rod((s*23,-51,65+i*2),(s*45,-53,65+i*6),.94,'804036',6,r2=.36)
        rod((0,-60.5,65),(s*4,-60.5,62),1.22,black)
        rod((s*4,-60.5,62),(s*7,-60,64),1.11,black)
        for z in (70,78):
            tri((s*32,-43,z),(s*41,-27,z+1),(s*37,-32,z+5),umber)
    ball((0,-60.4,68),(4.7,2,2.9),'903e3c',10,6)
    for i in (-1,0,1):
        x=i*10
        rod((x,-17,100-abs(i)*1.5),(x*.85,-37,98-abs(i)*1.5),3.8,umber,7,r2=3.1)
        rod((x*.85,-37,98-abs(i)*1.5),(x*.7,-46,89+abs(i)*2),3.1,umber,6,r2=.65)
    group('CatBody')
    ball((0,9,41),(28,42,26),ginger,20,13)
    ball((0,-8,34),(23,27,21),white,16,10)
    for y in (7,18,29):
        z=67-(y-9)**2*.008
        for s in (-1,1):
            rod((0,y,z),(s*21,y+3,z-8),3.5,umber,7,r2=2.5)
            rod((s*21,y+3,z-8),(s*27,y+2,z-17),2.6,umber,7,r2=.55)
    ball((0,-12,52),(31,28,10),jade,20,9)
    tri((-18,-37,52),(14,-37,52),(-3,-40,28),'249d9a')
    ball((1,-40,43),(6,4,6),'ffcb4a')
    for side in (-1,1):
        tri((17,-5,51),(31,27,51+side*11),(23,20,57),'33b8a6')
    for name,x,y in [('PawFL',-16,-15),('PawFR',16,-15),('PawBL',-17,30),('PawBR',17,30)]:
        group('Cat'+name)
        ball((x,y,22),(10,11.5,18),ginger,11,7)
        ball((x,y-4,10),(10.5,14,9.5),white,13,8)
    group('CatTail')
    p=(0,0,0)
    for j in range(10):
        q=(6*sin(.43*j),25*sin((j+1)*.265),6.1*j)
        c=white if j>=8 else umber if j in (2,5,7) else ginger
        rod(p,q,8.1,c,10)
        ball(q,8.1,c,10,7)
        p=q

def butterfly():
    group('Butterfly')
    ball((0,0,0),(3,13,3),'352434',12,8)
    for s in [-1,1]:
        rod((0,-11,1),(s*7,-18,5),.8,'321832',5)
        ball((s*7,-18,5),1.45,'!ffd373',7,5)
        group('WingR' if s==1 else 'WingL')
        for cx,cy,rx,ry,base,mid in [(14,11,13,13,'15b8d8','67f4ff'),(18,-7,18,14,'444bb3','269ff2')]:
            def spot(x,y,z):return (s*x,y,z)
            for scale,z,c in [(1,0,'282048'),(.84,.55,base),(.59,1.,mid)]:
                for j in range(15):
                    def outline(k):
                        a=2*pi*k/15
                        return spot(cx+scale*rx*cos(a),cy+scale*(ry*sin(a)-rx*.36*cos(a)),z)
                    tri(spot(cx,cy,z),outline(j),outline(j+1),c)
            for k in [-1,0,1]:
                ball(spot(cx+rx*.81,cy-4+k*4,1.55),1.74,'!ffefba',6,4)
        group('Butterfly')
    group('Halo')
    for j in range(13):
        a=j*2*pi/13
        q=(38*cos(a),38*sin(a),10*sin(a*3))
        vert=(0,3.4,5.3)
        horiz=(3,0,0)
        quad(add(q,vert),add(q,horiz),sub(q,vert),sub(q,horiz),'!ffcf65' if j%2 else '!adffff')
    group('CatLanding')
    for j in range(32):
        a=j*pi/16
        def pos(r,b):return (r*cos(b),r*sin(b),0)
        quad(pos(47,a),pos(50,a),pos(50,a+.125),pos(47,a+.125),'!fff481')

def build():
    cat()
    butterfly()
