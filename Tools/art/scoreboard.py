"""Paint the journal HUD from strokes, torn paper and letterpress glyphs.

Positions are in 1600 × 900 design pixels. A 1024 × 1024 atlas stores the
art at double resolution. Keep UV origins synchronized with trail_materials.
"""
from functools import lru_cache
from math import pi, sin, cos, radians
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 4
rng = Random(84018)
ink = '#3c4237'
green = '#1f534a'
rust = '#973e27'
cream = '#fff3cf'
brown = '#755034'
atlas = Image.new('RGBA', (2048, 2048))


def xy(p):
    return tuple(round(t*S) for t in p)


def begin(w, h):
    global sheet, d
    sheet = Image.new('RGBA', xy((w, h)))
    d = ImageDraw.Draw(sheet)


def finish(x, y):
    atlas.alpha_composite(sheet.resize((sheet.width//2, sheet.height//2),
                                       Image.Resampling.LANCZOS), (x*2, y*2))


def stroke(vertices, color, width=1):
    d.line([xy(p) for p in vertices], color, max(1, round(width*S)), joint='curve')


def shape(vertices, color, edge=None, width=1):
    d.polygon([xy(p) for p in vertices], color)
    if edge:
        stroke(vertices + [vertices[0]], edge, width)


def dot(x, y, r, color):
    d.ellipse(xy((x-r, y-r, x+r, y+r)), fill=color)


def oval(x, y, a, b, color, edge=None, width=1, angle=0):
    u, v = cos(radians(angle)), sin(radians(angle))
    shape([(x+a*cos(t)*u-b*sin(t)*v, y+a*cos(t)*v+b*sin(t)*u)
           for t in [i*pi/18 for i in range(36)]], color, edge, width)


@lru_cache(None)
def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/'+name, size*S)


def text(x, y, msg, size, color=ink, latin=False, weight=.42):
    face = font('Inkfree.ttf' if latin else 'simkai.ttf', size)
    l, t, r, b = d.textbbox((0, 0), msg, font=face)
    d.text((x*S-(l+r)/2, y*S-(t+b)/2), msg, font=face,
           fill=color, stroke_width=round(S*weight), stroke_fill=color)


def rag(x, y, w, h, k):
    # Ragged edges and hand-torn corners. k is the left-to-right rise.
    pts = [(x+3, y+1)]
    for i in range(7, w-7, 3):
        pts.append((x+i, y+k*i/w+rng.uniform(-.85, .85)))
    pts.append((x+w-2, y+k))
    for i in range(3, h-3, 2):
        pts.append((x+w+rng.uniform(-1.7, .8), y+i+k))
    pts.append((x+w-3, y+h+k-1))
    for i in range(w-6, 6, -3):
        pts.append((x+i, y+h+k*i/w+rng.uniform(-.85, .85)))
    pts.append((x+3, y+h-1))
    for i in range(h-3, 1, -2):
        pts.append((x+rng.uniform(-.8, 1.7), y+i))
    return pts


def paper(x, y, w, h, tilt=0, color='#fff4d6', ruling=0, fold=False):
    edge = rag(x, y, w, h, tilt)
    shadow = Image.new('RGBA', sheet.size)
    ImageDraw.Draw(shadow).polygon([xy((i+1, j+3)) for i, j in edge], '#381b16a6')
    sheet.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(2.2*S)))
    shape([(i, j+1.45) for i, j in edge], '#ae784c')
    shape(edge, color, '#e3c394', .7)
    # Dispersed wood fibres and mineral specks in a warm cotton stock.
    for _ in range(w*h//46):
        i = rng.uniform(4, w-4)
        j = rng.uniform(3, h-4)+tilt*i/w
        col = rng.choice(['#efddbb', '#eeddb9', '#fffadf', '#f9e4c0'])
        stroke([(x+i, y+j), (x+i+rng.uniform(.5, 2.4), y+j-.28)], col, rng.uniform(.34, .85))
    if ruling:
        for j in range(ruling, h-5, ruling):
            stroke([(x+3, y+j), (x+w/2, y+j+tilt*.5), (x+w-4, y+j+tilt)], '#d8dcc2', .85)
    if fold:
        shape([(x+w-19, y+h+tilt), (x+w-1, y+h-17+tilt),
               (x+w-2, y+h-3+tilt)], '#c39661')
        shape([(x+w-19, y+h+tilt), (x+w-2, y+h-18+tilt),
               (x+w-18, y+h-16+tilt)], '#ebcd97', '#d5ae78', .6)


def tape(x, y, w, h, angle, color, pattern='dots'):
    layer = Image.new('RGBA', xy((w+4, h+4)))
    pen = ImageDraw.Draw(layer)
    pen.polygon([xy(p) for p in rag(2, 2, w, h, 0)], color)
    if pattern == 'dots':
        for i in range(6, w, 9):
            for j in range(5, h, 7):
                n = i+(3 if j%2 == 0 else 0)
                pen.ellipse(xy((n-1.2, j-1.2, n+1.2, j+1.2)), '#fff9d4d9')
    else:
        for i in range(6, w, 9):
            pen.line([xy((i, 3)), xy((i, h+1))], '#fff6c882', 3*S)
        pen.line([xy((3, h*.5+2)), xy((w, h*.5+2))], '#fff6c87d', 3*S)
    layer = layer.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    sheet.alpha_composite(layer, (round(x*S-layer.width/2), round(y*S-layer.height/2)))


def swash(x, y, w, h, color, dy=0):
    shape(rag(round(x-w/2), round(y-h/2-dy/2), w, h, dy), color)


def sparkle(x, y, size, color):
    shape([(x+size*sin(i*pi/4)*(.25 if i%2 else .82),
            y+size*cos(i*pi/4)*(.32 if i%2 else 1.2)) for i in range(8)], color)


def flower(x, y, s, tint='#e77e41'):
    for k in range(5):
        a = k*pi*.4+.2
        oval(x+s*4*cos(a), y+s*4*sin(a), 3.6*s, 2.4*s, tint, angle=a*180/pi)
    dot(x, y, 2.9*s, '#ac572b')
    dot(x-.2, y-.3, 2.2*s, '#fdd25c')


def sprig(x, y, s, side=1, bloom='#ed8457'):
    stroke([(x, y), (x+side*s*7, y-s*18), (x+side*s*12, y-s*39)], '#506d4e', 1.5*s)
    for n, (i, j) in enumerate([(9, 9), (1, 18), (15, 22), (6, 32)]):
        col = ['#5d976f', '#8ca95b', '#5f956e', '#9db461'][n]
        oval(x+i*s*side, y-j*s, 3*s, 8*s, col, angle=side*(-36 if n%2 else 52))
    flower(x+12*s*side, y-40*s, s, bloom)


def butterfly(x, y, scale, index=-1):
    # Empty sticker silhouettes on the sheet, then colored ink as each is collected.
    colors = [('#6fc6b4','#38848e'),('#ffbd55','#d96940'),('#84b4d5','#66699e'),
              ('#ffa88b','#bc5864'),('#b3c665','#5b9168'),('#ffdc6a','#ea764b')]
    top, bottom = colors[index] if index >= 0 else ('#ebe2bc', '#e0d7af')
    outline = '#533f32' if index >= 0 else '#af986f'
    for sign in [-1, 1]:
        def pts(arr):
            return [(x+sign*i*scale, y+j*scale) for i, j in arr]
        shape(pts([(0,1),(5,-6),(13,-10),(15,-9),(14,-3),(10,2),(5,3)]),top,outline,1)
        shape(pts([(1,2),(7,1),(10,3),(10,7),(6,10),(3,8)]),bottom,outline,1)
        stroke(pts([(0,-1), (1,-5), (4,-7)]), outline, .95)
        if index >= 0:
            dot(x+sign*10*scale, y-4*scale, 1.5*scale,'#fff8d7')
            dot(x+sign*7*scale, y+5*scale, 1.15*scale,'#ffeeb6')
    oval(x, y, 1.45*scale, 6*scale, outline)


def paw(x, y, s, color):
    oval(x, y+3*s, 7*s, 5*s, color)
    for i, j in [(-8,-2), (-3,-7), (3,-7), (8,-2)]:
        oval(x+i*s, y+j*s, 2.45*s, 3.3*s, color, angle=-3*i)


def key(x, y, w, word, shade='#add9c5'):
    swash(x, y+2, w, 23, '#7f714e', 1)
    swash(x, y, w, 23, shade, 1)
    text(x, y-1, word, 18, green, word.isascii(), .6)


# Progress page, with a reserved watercolor medallion for the Rive butterfly.
begin(360, 118)
paper(16, 11, 324, 88, 5, '#8ab59a')
paper(11, 17, 330, 87, -6, ruling=22, fold=True)
oval(65, 64, 35, 33, '#e3e6ba')
oval(64, 64, 30, 30, '#d5e5cc')
for i in range(32):
    a = 2*pi*i/32
    dot(65+33*cos(a), 64+32*sin(a), .78, '#7d995f')
swash(161, 46, 108, 9, '#ffd989', -3)
text(162, 39, '扑蝶小径', 26, green, weight=.64)
stroke([(109, 56), (187, 54), (218, 55)], '#c28742', 1)
text(287, 41, '/ 6', 25, brown, True, .67)
for i in range(6):
    butterfly(116+36*i, 78, .93)
tape(51, 18, 71, 18, 12, '#e8ad40ce', 'check')
tape(321, 19, 44, 14, -22, '#73ad99cb')
sprig(18, 98, .95)
sparkle(89, 33, 5.7, '#ce7e30')
sparkle(31, 45, 3.5, '#ce7e30')
finish(0, 0)

# Individual progress stickers and complete hand-lettered digit set.
for i in range(6):
    begin(36, 32)
    butterfly(18, 16, .93, i)
    finish(630+36*i, 60)
for i in range(10):
    begin(30, 42)
    text(15, 21, str(i), 29, green, True, .72)
    finish(620+30*i, 0)

# Timer slip.
begin(246, 98)
paper(12, 15, 216, 59, 2, fold=True)
tape(201, 17, 49, 15, -17, '#e49b7acb')
swash(149, 56, 75, 8, '#f5d488', 1)
text(86, 46, '用时', 20, brown)
text(201, 46, '秒', 20, brown)
oval(42, 28, 5, 6, cream, brown, 1.8)
oval(42, 46, 17, 17, '#e1a54f', brown, 1.5)
oval(42, 46, 13, 13, '#fff9db', brown)
for i in range(12):
    dot(42+10*cos(i*pi/6), 46+10*sin(i*pi/6), .8, brown)
stroke([(41, 37), (42, 46), (49, 43)], brown, 2)
dot(42, 46, 2, rust)
finish(365, 0)

# Contextual notes, in two columns of 11 slips. Longest line is 10 characters.
hints = [
    '顺着箭头寻找蝴蝶', '轻按空格，伸爪拍蝶', '扑到了！继续追下一只',
    '扑空了，等蝴蝶飞低', '从木桥过河', '方向键瞄准，松开飞扑', '撞晕了，稍等一下',
    '惊飞了！放慢脚步', '轻步靠近，或蓄力飞扑', '飞扑中', '伸爪！', '先跳上苔石',
    '跳上木栅栏', '从高处起跳，空中扑蝶', '太高了，先找低处', '松开空格，稳稳落脚',
    '蓄力瞄准高处', '跳上钟楼的瓦檐', '跳上红色邮筒', '从邮筒跳上屋檐',
    '沿瓦片走上屋脊', '落点受阻，换个方向',
]
for i, msg in enumerate(hints):
    rng.seed(92)  # Don't flicker the paper grain when changing between equal widths.
    begin(330, 74)
    w = 22*len(msg)+90
    x = (330-w)//2
    danger = i in (3, 6, 7, 14, 21)
    color = rust if danger else green
    shade = '#fac3a1' if danger else '#b6debb' if i in (2, 15) else '#fbd88a'
    paper(x, 13, w, 45, 1, '#ffedd4' if danger else '#fff4d9')
    swash(171, 45, w-91, 7, shade, -1)
    text(171, 35, msg, 21, color, weight=.58)
    tape(x+7, 32, 35, 13, 70, '#ea8668be' if danger else '#80b8a8d5')
    paw(x+26, 36, .83, '#cd5b3a' if danger else '#b97c3c')
    sparkle(x+w-17, 33, 5, '#d07b38')
    sparkle(x+w-23, 42, 2.9, '#deb03d')
    finish(i//11*330, 120+i%11*74)


def kitten(x, y):
    # A small orange tabby doodle on the finish card.
    oval(x, y+19, 32, 7, '#c8c59f')
    shape([(x-21,y-16), (x-25,y-45), (x-8,y-31), (x+8,y-31),
           (x+25,y-45), (x+21,y-15)], '#eb9a49', brown, 2)
    for s in (-1, 1):
        shape([(x+20*s,y-23), (x+21*s,y-38), (x+12*s,y-29)], '#dc7255')
    oval(x, y-7, 26, 22, '#f1a352', brown, 1.6)
    for i in (-1, 0, 1):
        stroke([(x+7*i,y-27), (x+5*i,y-20)], '#bc5d31', 3.6)
    oval(x, y+4, 14, 10, '#fff6d2')
    for s in (-1, 1):
        oval(x+s*10, y-8, 2.2, 3.3, ink)
        oval(x+s*17, y-3, 4.2, 2.4, '#ea7860')
        stroke([(x,y+1), (x+s*3,y+4), (x+s*7,y+3)], brown, 1.5)
        for j in (0, 1):
            stroke([(x+s*19,y+2+j*2), (x+s*31,y-1+j*8)], brown, 1)
        oval(x+12*s,y+14,9,6,'#fff5d7',brown,1.5)
    shape([(x-4,y-2), (x+4,y-2), (x,y+2)], '#874739')


# Victory postcard. The animation lands over the round stamp at the top right.
begin(356, 462)
paper(18, 12, 315, 421, 8, '#7ca790')
paper(12, 24, 323, 419, -11, ruling=27, fold=True)
tape(73, 25, 95, 23, 12, '#dfae4fea', 'check')
tape(279, 21, 72, 18, -13, '#77b7a2dd')
stroke([(37, 51), (37, 413)], '#edb6a2', 1.1)
text(111, 68, '风铃溪 · 扑蝶手记', 16, green)
text(274, 74, '6/6', 24, rust, True, .75)
oval(178, 130, 56, 49, '#e3e9cc')
sprig(105, 167, 1.2, -1)
sprig(251, 167, 1.2)
for x, y, s in [(117,101,6),(98,90,4),(230,91,5),(245,109,8)]:
    sparkle(x,y,s,'#d89832')
swash(178, 221, 243, 13, '#ffd27b', -3)
text(178, 209, '六只蝴蝶都找到了！', 27, green, weight=.65)
for i in range(6):
    butterfly(76+41*i, 258, 1, i)
text(128, 310, '用时', 20, brown)
text(239, 310, '秒', 20, brown)
key(163, 375, 34, 'R', '#ffd281')
text(237, 375, '再玩一回', 21, green)
kitten(86, 393)
sprig(55, 426, .83, -1)
sprig(285, 424, .97)
flower(279, 413, .77, '#e7ac3a')
finish(666, 120)

# The gauge uses a full colored strip with a dry brush edge and a moving paw.
for filled in [False, True]:
    rng.seed(172)
    begin(354, 64)
    paper(10, 9, 331, 43, -1)
    text(48, 30, '蓄力', 19, brown)
    swash(201, 30, 238, 16, '#ed994e' if filled else '#dfdaba')
    stroke([(82, 39), (212, 38), (320, 39)], brown, 1)
    if filled:
        stroke([(84, 26), (175, 26), (316, 24)], '#ffca69', 2)
        stroke([(86, 34), (206, 35), (315, 34)], '#d46a38', 1.7)
    for x in (161, 240):
        stroke([(x, 21), (x+1, 39)], '#76573c', 1.4)
    finish(666, 600+int(filled)*68)
begin(32, 32)
paw(16, 16, 1.26, cream)
paw(16, 16, .95, '#85412c')
finish(666, 738)

# A cut-out compass arrow, pointing right in the atlas. Rotate about its pin in UE.
begin(60, 50)
outline = [(7, 21), (28, 20), (25, 10), (51, 24), (26, 40), (29, 29), (7, 30), (11, 25)]
stroke([(x+1, y+2) for x, y in outline+[outline[0]]], '#4d33199f', 9)
stroke(outline+[outline[0]], '#fff3cf', 7)
shape(outline, '#ffbd46', green, 2.1)
stroke([(15, 23), (34, 23), (31, 17)], '#fff2b6', 2.1)
stroke([(31, 33), (43, 26)], '#dd6d32', 1.9)
finish(720, 744)

# A narrow strip of masking paper keeps all keyboard prompts readable.
begin(1024, 84)
paper(23, 14, 974, 51, 1)
tape(28, 38, 54, 15, 65, '#79afa1d4')
tape(990, 41, 50, 15, 65, '#e6a24fd0', 'check')
for x, w, k, label, lw in [(84,68,'WASD','走动',39), (211,63,'Shift','跑步',39),
                            (329,56,'Ctrl','潜行',39), (442,58,'空格','轻按拍蝶 · 按住蓄力，松开飞扑',264),
                            (783,36,'R','重开',39),(880,36,'C','近景',39)]:
    key(x,40,w,k,'#f9ce79' if k=='空格' else '#b0dbc9')
    text(x+w/2+8+lw/2,40,label,18,ink)
flower(965, 40, 1.12)
finish(0, 940)
if __name__ == '__main__':
    atlas.save(Path(__file__).with_name('T_TrailUI.png'))
