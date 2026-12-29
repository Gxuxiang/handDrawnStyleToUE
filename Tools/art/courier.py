"""Pip, the enamel mail courier. Three independently posed parts share the ground pivot."""
from math import cos, sin, pi
from artkit import group, ball, box, rod, quad, tri, ring, add, rotfn

MILK, CREAM, TAUPE = 'FFF3D8', 'F9DEB1', 'B78154'
HONEY, BRASS, COCOA = 'FFCB59', 'D28435', '663728'
INK, SCREEN, LIGHT = '243147', '101C34', '!72F7FF'
SEA, JADE, PINE = '236B70', '34897A', '173D49'
TOMATO, SCARLET = 'DB4125', '9B2820'


def frame(origin, rotation):
    rotate = rotfn(rotation)
    return lambda x, y, z: add(origin, rotate((x, y, z)))


def casing(f):
    # Contours progress from the visor out to the rounded porcelain back.
    layers = [
        (-35, 31, 21, 13, SCREEN), (-34, 33, 23, 14, INK),
        (-33, 34, 24, 14, BRASS), (-32, 36, 26, 15, HONEY),
        (-28, 40, 30, 17, MILK), (-21, 43, 33, 19, MILK),
        (-12, 44, 34, 20, 'FFF0D0'), (8, 44, 34, 20, CREAM),
        (9, 43, 33, 19, TAUPE), (10, 44, 34, 20, BRASS),
        (18, 43, 33, 20, CREAM), (25, 39, 31, 19, 'FFE8BC'),
        (30, 32, 26, 16, MILK), (32, 20, 18, 12, CREAM)]
    previous = None
    for y, width, height, radius, color in layers:
        rim = []
        for k, (sx, sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(7):
                a = (k+i/6)*pi/2
                rim.append(f(sx*(width-radius)+radius*cos(a), y, sz*(height-radius)+radius*sin(a)))
        for i in range(len(rim)):
            if previous:
                quad(previous[i-1], rim[i-1], rim[i], previous[i], color)
            else:
                tri(f(0, y, 0), rim[i-1], rim[i], color)
        previous = rim
    for i in range(len(rim)):
        tri(f(0,32,0),rim[i],rim[i-1],CREAM)
    # Glass reflections and two smiling luminous crescent eyes.
    quad(f(-26,-35.1,12), f(-14,-35.1,12), f(-9,-35.1,17), f(-21,-35.1,17), '364662')
    quad(f(-11,-35.1,12), f(-8,-35.1,12), f(-3,-35.1,17), f(-6,-35.1,17), '273951')
    for sign in (-1, 1):
        for i in range(9):
            theta = pi*i/8
            x = sign*13 + 6.2*cos(theta)
            z = -3+7.2*sin(theta)
            point = f(x,-35.3,z)
            if i:
                rod(prev, point, 2.25, LIGHT, 6)
            ball(point, 2.26, LIGHT, 6, 4)
            prev = point
        ball(f(21*sign,-35.2,-9), (3.8,1,1.6), '!FF8F78')
        # Earpiece with brass hoop, teal cap and nested rivet.
        rod(f(sign*40,0,0),f(sign*46,0,0),15,COCOA,20)
        rod(f(sign*46,0,0),f(sign*50,0,0),14,BRASS,20,12)
        ring(f(sign*50,0,0),10.7,1.7,HONEY,'x')
        rod(f(sign*50,0,0),f(sign*51,0,0),9,SEA,18)
        ball(f(sign*51,0,0),(2,4,4),MILK)
    for i in range(-2,3):
        box(f(i*5,32.15,3),(2,1,12-abs(i)*2),TAUPE,(-17,0,0))
    ball(f(0,32,-10),(4,2,4),BRASS)


def cap():
    f=frame((2,2,105),(-11,5,0))
    ball(f(0,-14,0),(29,21,3.2),PINE,20,8)
    rod(f(0,0,-3),f(0,0,6),23,PINE,24,26)
    rod(f(0,0,4),f(0,0,6.5),26,HONEY,24,26.6)
    rod(f(0,0,6),f(0,1,12),27,SEA,24,29.4)
    ball(f(0,1,12),(29.5,29.5,5.8),JADE,22,10)
    ball(f(0,0,17.5),(3.2,3.2,2),HONEY)
    # Cloisonné envelope badge.
    box(f(0,-28,8),(18,3,13),BRASS,(-11,5,0))
    box(f(0,-30,8),(16,2,10.5),MILK,(-11,5,0))
    for sign in (-1,1):
        rod(f(sign*7.8,-31.2,12.9),f(0,-31.2,6.8),.8,BRASS)
    ball(f(0,-31.6,7),1.7,TOMATO)
    # The spring is intentionally off-axis for a readable silhouette.
    a=(-31,0,95)
    b=(-40,0,126)
    rod(a,b,1.65,COCOA)
    for i in range(4):
        ring((-33-.8*i,0,102+3*i),2.8,1.2,BRASS,'z',10,5)
    ball(b,7.6,BRASS,14,8)
    ball((-40,-2,128),6.5,'!FFB53C',12,8)
    ball((-42,-7,131),2.3,'!FFF5B8')


def postbag():
    f=frame((28,27,48),(0,10,-12))
    rot=(0,10,-12)
    for s in (-1,1):
        rod(f(13*s,-9,8),f(11*s,-22,26),2.5,COCOA)
    box(f(0,0,0),(39,18,26),COCOA,rot)
    box(f(0,2,0),(37,16,24),'B96337',rot)
    box(f(0,3,12),(31,3,15),MILK,rot)
    for s in (-1,1):
        rod(f(s*15,5,19),f(0,5,12),.65,BRASS)
    box(f(0,10,6),(39,4,15),'E38B44',rot)
    for s in (-1,1):
        box(f(11*s,12,2),(4,3,21),COCOA,rot)
        box(f(11*s,14,1),(5,1.5,5),HONEY,rot)


def boots(s):
    group('CourierLeft' if s < 0 else 'CourierRight')
    x=s*17
    ball((x,-5,4.1),(14.3,18.6,4.1),COCOA,16,8)
    ball((x,-6,10),(14,18,8.9),PINE,16,8)
    ball((x,-7,12),(13.7,17,8.4),SEA,16,8)
    rod((x,0,13),(x,0,22),11.6,BRASS,14,12)
    ring((x,0,21),11,1.6,HONEY,'z')
    rod((x,0,20),(x,0,42),6.3,COCOA,12)
    for z in (25,30,35):
        ring((x,0,z),6.8,1.65,TAUPE,'z',12,6)
    ball((x+s*11,-2,16),2.6,HONEY)


def build():
    group('CourierBody')
    casing(frame((0,0,74),(-17,0,0)))
    cap()
    postbag()
    ball((0,0,38),(32,25,14),SCARLET,18,8)
    ball((0,-2,42),(35,28,10),TOMATO,20,8)
    ball((-26,-15,41),(10,10,9),'EF5629')
    for j in (0,1):
        start=(-25,-14,41)
        middle=(-41-j,1+j*6,34+j*5)
        tip=(-52-j*6,15+j*3,29+j*7)
        rod(start,middle,7,SCARLET if not j else TOMATO,7,6)
        rod(middle,tip,6,SCARLET if not j else 'FA6528',7,3)
    for s in (-1,1):
        rod((s*34,0,54),(s*39,-8,36),5,COCOA,9)
        ball((s*39,-8,35),(8,8.5,10),CREAM,12,8)
        ball((s*35,-14,36),4,MILK)
    boots(-1)
    boots(1)
