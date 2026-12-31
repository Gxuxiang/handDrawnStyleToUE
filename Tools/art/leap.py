"""Generate the training garden's dry-stone walls, pennants and articulated bees."""
import sys
from random import Random
from artkit import *
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from leap_layout import LANES, DEPTH
rng=Random(728)
u=rng.uniform
pick=rng.choice

def petal(x,y,z,r,c):
    for i in range(5):
        a=i*pi*.4
        ball((x+cos(a)*r*.61,y,z+sin(a)*r*.61),(r*.45,r*.28,r*.48),c,6,4)
    ball((x,y-r*.24,z),r*.39,'!ffd273',7,4)

def tuft(x,y,z,s):
    for j in range(4):
        a=u(-.8,.8)
        h=s*u(.55,1.2)
        k=u(-5,5)
        tri((x+k-4,y,z-2),(x+k+4,y,z-2),(x+k+h*a,y+u(-5,5),z+h),pick(['759349','98b346','617740','b8c357']))

def block(x,z,w,h,col):
    # Tapered clay limestone blocks, with bevels and irregular mortar.
    dx=w/2
    dz=h/2
    b=u(3,6)
    loop=[(-dx+b,-dz),(dx-b,-dz),(dx,-dz+b),(dx,dz-b),(dx-b,dz),(-dx+b,dz),(-dx,dz-b),(-dx,-dz+b)]
    y=-79-u(0,3)
    front=[(x+a,y,z+c+u(-1.5,1.5)) for a,c in loop]
    rim=[(x+a*.92,y-4,z+c*.85) for a,c in loop]
    back=[(i,78,k) for i,j,k in front]
    for k in range(8):
        j=(k+1)%8
        quad(front[k],back[k],back[j],front[j],tint(col,.84))
        quad(front[k],front[j],rim[j],rim[k],tint(col,1.08 if k in (3,4,5) else .9))
        tri((x,y-4,z),rim[k],rim[j],col)
    for _ in range(4):
        p=x+u(-.33,.33)*w
        v=z+u(-.29,.29)*h
        tri((p-4,y-4.4,v),(p+u(3,10),y-4.4,v+2),(p+3,y-4.4,v+u(3,6)),tint(col,u(.79,1.17)))

def wall(left,right,top,is_pair):
    x=(left+right)*.5
    w=right-left
    box((x,0,(top-18)/2),(w-5,150,top-16),'755442')
    n=round((top-23)/47)
    h=(top-23)/n
    for row in range(n):
        count=3+row%2
        cuts=[left]+[left+w*k/count+u(-13,13) for k in range(1,count)]+[right]
        for a,b in zip(cuts,cuts[1:]):
            block((a+b)*.5,(row+.5)*h,b-a-2,h-2,pick(['bf9678','c4a17e','d1ac88','b58d79','c69e8c','ae8773']))
    box((x,0,top-20),(w+8,172,13),'815139')
    box((x,0,top-12),(w+11,178,10),'daa362')
    box((x,0,top-5),(w+7,174,11),'82933b')
    for j in range(38):
        xx=u(left+3,right-3)
        ball((xx,-85,top-6),(u(5,16),8,u(4,13)),pick(['9aa444','778c39','c4c949']),7,4)
        tuft(xx,68,top,24)
    for j in range(7):
        xx=u(left+5,right-5)
        count=rng.randrange(2,8)
        for k in range(count):
            z=top-14-12*k
            xx+=u(-4,4)
            a=xx+(-1)**k*7
            ball((a,-94,z),(10,4,8),pick(['427344','5b853f','7ca443','99b841']),7,4)
            if k==count-1:petal(a,-98,z,6,pick(['fff5cd','ffa074','f49782']))
    for j in range(65):
        xx=u(left-26,right+26)
        yy=u(-116,-89)
        tuft(xx,yy,1,u(11,32))
        if j%7==0:petal(xx,yy,18,7,pick(['ffb782','fffbea','fffbea']))
    # Painted turquoise rail with repeated ivory chevrons marks grippable faces.
    if is_pair:
        sign=1 if x<0 else -1
        a=(right if sign==1 else left)-sign*14
        box((a,-90,top/2-14),(27,9,top-30),'715039')
        box((a,-96,top/2-14),(21,7,top-32),'307d74')
        for z in range(36,round(top)-40,52):
            for d in [-1,1]:beam((a+d*7,-101,z),(a,-101,z+8),4,4,'!fff2bc')
    # A stitched forked flag on the safe landing, behind the running plane.
    rod((x,52,top),(x,52,top+94),3,'764330')
    ball((x,52,top+94),6,'!ffd262')
    for i in range(2):
        pts=[(x+dx,52,top+dz) for dx,dz in [(0,89),(0,55),(65,58),(49,73),(66,90)]]
        for k in range(1,4):
            a,b=pts[k:k+2]
            tri(pts[0],a if i else b,b if i else a,'e05d40')
    petal(x+20,50,top+72,11,'fff0c1')
    for side in [-1,1]:
        for k in range(4):
            p=x+side*(w*.45-k*13)
            petal(p,55,top+u(8,20),u(6,9),pick(['fff9bf','ffb75f','f18e83']))

def bee():
    group('Bumble')
    # Little chestnut cheeks, charcoal bands, boots and bent feelers.
    ball((-4,0,0),(30,21,22),'ffb22f',16,10)
    for x,r in [(-21,18),(-6,22),(10,19)]:
        rod((x-4,0,0),(x+4,0,0),r+.8,'503133',16,r2=r+1.3)
    rod((-30,0,0),(-43,0,-2),7,'4e3037',8,r2=.6)
    for side in (-1,1):
        ball((14,side*6,5),(18,19,19),'ffc342',14,9)
        for x in (9,26):
            ball((x,side*23,8),(3.7,3.1,5.8),'391e28')
            ball((x+1,side*26,10),1.5,'!ffffec')
            ball((x-3,side*23,1),(4,1.4,2.4),'e67952')
    for d in (-1,1):
        rod((14+d*5,-7,19),(14+d*12,-8,32),1.5,'533540')
        ball((14+d*12,-8,32),3.6,'6b3437')
    for x in [-15,5]:
        ball((x,-10,-19),(5,6,5),'512d30')
    group('Buzz')
    for i in (-1,1):
        ball((-13,i*14,11),(18,6,15),'a0d8c9',10,7)
        ball((-13,i*14-3,13),(16,6.6,14),'e5faf7',10,7)
        rod((0,0,0),(-17,i*14,16),1.5,'c6d8bb')

if __name__=='__main__':
    for index,(_,_,walls) in enumerate(LANES):
        group('Rise'+str(index+1))
        for l,r,z in walls:wall(l,r,z,index==1)
    bee()
    export('Leap')
