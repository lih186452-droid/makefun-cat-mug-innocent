import errno
import math
import random
import struct
import zlib
from pathlib import Path

ink, cream, ginger, stripe = '35272a', 'fff4da', 'f69a48', 'cc582c'
pink, sea, deep, white = 'ff958c', '23c8bd', '078787', 'fffefa'
coffee, light = '733921', 'b46232'
N = 2048
rows = [bytearray.fromhex('ffe9b6' * N) for _ in range(N)]


def fill(color, points):
    # Collect intersections at pixel centers, then paint even-odd spans.
    cuts = {}
    a, b = points[-1]
    for x, y in points:
        lo, hi = sorted((math.ceil(2*b-.5), math.ceil(2*y-.5)))
        for j in range(max(0, lo), min(N, hi)):
            i = round(2*a + (j+.5-2*b)*(x-a)/(y-b))
            cuts.setdefault(j, []).append(max(0, min(i, N)))
        a, b = x, y
    rgb = bytes.fromhex(color)
    for j, xs in cuts.items():
        xs.sort()
        for l, r in zip(xs[::2], xs[1::2]):
            rows[j][3*l:3*r] = rgb*(r-l)


def line(points, width=8, color=ink):
    rgb = bytes.fromhex(color)
    for (a,b), (x,y) in zip(points, points[1:]):
        n = max(1, math.ceil(math.hypot(x-a,y-b)))
        for k in range(n+1):
            u, v = 2*(a+(x-a)*k/n), 2*(b+(y-b)*k/n)
            for j in range(max(0,math.ceil(v-width)), min(N,math.ceil(v+width))):
                d = math.sqrt(max(0,width**2-(j-v)**2))
                l, r = max(0,round(u-d)), min(N,round(u+d))
                if r > l:
                    rows[j][3*l:3*r] = rgb*(r-l)


def shape(c, p, w=0):
    if c:
        fill(c,p)
    if w:
        line(p + p[:1],w)


def oval(c,x,y,a,b,w=0,angle=0):
    s,t = math.sin(angle),math.cos(angle)
    p = []
    for i in range(96):
        u,v = a*math.cos(i*math.pi/48),b*math.sin(i*math.pi/48)
        p.append((x+t*u-s*v,y+s*u+t*v))
    shape(c,p,w)


def curve(x,y,*args):
    p = [(x,y)]
    for a,b,c,d,e,f in zip(*[iter(args)]*6):
        for i in range(1,33):
            t = i/32
            s = 1-t
            p.append((s**3*x+3*s*s*t*a+3*s*t*t*c+t**3*e,
                      s**3*y+3*s*s*t*b+3*s*t*t*d+t**3*f))
        x,y = e,f
    return p


def blob(c,w,*args):
    shape(c,curve(*args),w)


def pen(w,c,*args):
    line(curve(*args),w,c)


fill('ffc59f',[(0,729),(1024,726),(1024,1024),(0,1024)])
line([(0,729),(380,730),(1024,726)],7)
oval('e99675',362,802,327,53)
oval('e99675',831,832,179,45)

# Tail curls up behind the cup.
tail = curve(475,765,585,783,694,716,660,618,643,566,601,563,611,521)
line(tail,92)
line(tail,75,ginger)
for x,y,a in [(660,617,-.4),(667,667,.1),(646,713,.7),(608,745,1.1)]:
    oval(stripe,x,y,36,12,0,a)

# Haunches, bib and matched slippers
blob(ginger,9,177,423,151,532,59,569,68,725,64,817,141,819,213,803,
     277,818,402,810,452,808,564,824,599,773,570,665,550,574,495,532,467,424)
for side in [-1,1]:
    def X(v):
        return 320+side*v
    for y,r in [(618,212),(660,235),(704,243)]:
        blob(stripe,0,X(r),y,X(r-30),y+4,X(r-46),y-6,X(r-62),y-11,
             X(r-47),y+14,X(r-22),y+26,X(r+2),y+21)
blob(cream,0,167,485,148,566,239,590,206,670,191,756,247,789,320,796,
     427,805,440,736,433,653,410,580,489,558,478,479)
for s in [-1,1]:
    def X(v):
        return 320+s*v
    pen(8,ink,X(142),613,X(153),664,X(131),697,X(137),754)
    pen(7,ink,X(13),655,X(8),688,X(15),722,X(9),767)
    blob(cream,8,X(137),733,X(158),749,X(171),781,X(153),808,
         X(132),838,X(21),835,X(10),810,X(0),785,X(7),750,X(12),738)
    pen(15,cream,X(129),733,X(104),731,X(47),737,X(21),737)
    for v in (55,105):
        pen(6,ink,X(v),823,X(v+1),810,X(v-1),801,X(v-5),795)

# Single head contour keeps the ears continuous with the cheeks.
head = curve(73,236,66,173,64,34,91,31,120,27,198,92,223,111,
             283,93,363,94,419,112,462,80,532,24,553,36,
             575,49,573,181,565,235,622,327,600,437,519,488,
             422,555,215,551,119,481,41,424,22,323,73,236)
shape(ginger,head)
for s in [-1,1]:
    def X(v):
        return 320+s*v
    blob(pink,6,X(214),196,X(221),146,X(220),99,X(215),77,
         X(190),87,X(161),114,X(143),137,X(170),148,X(199),173,X(214),196)
    for y in (329,374):
        blob(stripe,0,X(271),y,X(249),y+13,X(223),y+16,X(196),y+12,
             X(213),y+34,X(252),y+42,X(266),y+31)
for x,d in [(244,27),(320,0),(396,-27)]:
    y = 100 if d==0 else 107
    blob(stripe,0,x-19,y,x-17,y+52,x+d-8,193 if d else 208,x+d,192 if d else 210,
         x+d+12,185,x+23,y+34,x+19,y)
blob(cream,0,63,402,128,381,236,429,291,345,315,305,331,323,350,348,
     404,424,505,381,575,403,509,584,128,582,63,402)
shape(None,head,9)
for s in [-1,1]:
    x = 320+s*121
    oval('ffac89',x+s*43,396,40,16)
    oval('eab45d',x,315,79,73,8)
    oval(ink,x-9,307,64,62)
    oval(white,x-32,281,19,18)
    oval(white,x+12,314,8,8)
    pen(11,ink,x-s*38,205,x-s*25,195,x-s*6,202,x+s*9,211)
    for i in range(3):
        pen(5,ink,320+s*174,414+i*14,320+s*214,399+i*20,
            320+s*257,392+i*31,320+s*299,392+i*39)
    for dx,dy in [(61,401),(81,417),(52,425)]:
        oval('ad7353',320+s*dx,dy,3,3)
line([(320,397),(320,411)],6)
pen(6,ink,290,418,305,427,315,416,320,411,327,419,336,426,350,417)
blob(pink,6,300,383,300,372,340,372,340,383,340,390,324,401,320,400,
     314,400,299,390,300,383)

# Coffee flows back from the lip in a scalloped sheet.
blob(coffee,7,763,799,840,849,777,924,681,926,615,928,641,975,518,967,
     429,961,436,936,334,942,211,951,183,899,262,881,
     324,866,421,893,442,826,451,823,450,856,481,854,
     562,893,632,779,763,799)
pen(8,light,282,905,336,922,410,892,474,924)
pen(6,light,525,943,564,948,590,936,596,930)
oval(coffee,448,811,21,16)
pen(5,ink,425,794,422,804,422,813,425,824)
pen(4,light,439,805,443,801,450,801,454,803)
oval(coffee,191,871,19,10,5)
oval(coffee,224,852,7,5)

# Mug, in local coordinates along its tilted axis
def mug(x,y):
    return (737+.94*x+.342*y,780-.342*x+.94*y)

handle = [mug(*p) for p in curve(71,-92,42,-191,179,-205,162,-89)]
line(handle,43)
line(handle,27,sea)
def band(c,l,r,w):
    p = curve(l,-113,l+46,-112,r-21,-104,r,-101,
              r+66,-94,r+66,94,r,101,r-61,105,l+45,113,l,113)
    shape(c,[mug(*q) for q in p],w)

band(white,0,194,9)
band(sea,0,95,7)
pen(9,white,750,667,766,662,780,658,790,655)
oval(white,737,780,73,114,9,-.349)
oval('ffeacb',737,780,54,94,6,-.349)
blob(coffee,0,694,812,712,790,773,799,800,789,809,834,768,878,737,866,
     707,854,695,842,694,812)
pen(6,light,706,817,730,807,763,815,779,806)
oval(coffee,*mug(194,21),30,24,0,-.349)
for x,y,a in [(161,-12,-.7),(182,-34,-.45),(208,-34,-.2),(228,-12,.1)]:
    oval(coffee,*mug(x,y),10,14,0,a)
for x,y,a in [(615,812,-.95),(649,792,-.4),(579,828,-1.25)]:
    oval(coffee,x,y,7,12,4,a)
pen(7,white,731,609,766,557,686,548,720,498,735,476,743,468,733,446)


def chunk(tag,data):
    return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))


def render():
    rng = random.Random(46)
    raw = bytearray()
    for a,b in zip(rows[::2],rows[1::2]):
        raw.append(0)
        row = bytearray(3072)
        for j in range(3):
            row[j::3] = bytes((p+q+r+s+2)//4 for p,q,r,s in
                              zip(a[j::6],a[j+3::6],b[j::6],b[j+3::6]))
        for i in rng.sample(range(1024),82):
            shade = rng.randrange(3,14)
            for k in range(i*3,i*3+3):
                row[k] = max(0,row[k]-shade)
        raw.extend(row)
    header = struct.pack('>IIBBBBB',1024,1024,8,2,0,0,0)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)
            +chunk(b'IDAT',zlib.compress(raw,7))+chunk(b'IEND',b''))


if __name__ == '__main__':
    data = render()
    path = Path('/output/entry.png')
    try:
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
    except OSError as error:
        if error.errno not in (errno.EROFS, errno.EACCES, errno.EPERM):
            raise
        path = Path('entry.png')
        path.write_bytes(data)
    print(path,len(data))
