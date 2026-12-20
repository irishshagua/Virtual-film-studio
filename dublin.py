"""Liffey Patrol. A procedural moving travel poster."""
from math import sin, cos, pi, hypot, sqrt
from random import Random
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

ink = '#112237'
cream = '#ffe4ae'
gold = '#ffae54'
rng = Random(21)
canvas = Image.new('RGB', (1280,720))
d = ImageDraw.Draw(canvas)


def label(x,y,msg,size):
    font = ImageFont.truetype('DejaVuSans-Bold.ttf',size)
    d.text((x,y),msg,cream,font,anchor='mm')


def backdrop():
    for y in range(420):
        d.line((0,y,1280,y),tuple(int(a+(b-a)*min(1,y/280))
               for a,b in zip((72,87,144),(255,158,103))))
    d.ellipse((744,66,928,250),'#ffdf95')
    for _ in range(55):
        x,y = rng.randrange(1280),rng.randrange(35,180)
        d.ellipse((x,y,x+rng.randrange(35,240),y+rng.randrange(2,7)),'#eda195')
    # Quayside terrace, chimney stacks and shopfronts
    for x in range(-30,1280,85):
        y = rng.randrange(186,260)
        color = rng.choice(['#844654','#ae594a','#495273','#63415b'])
        d.rectangle((x,y,x+84,370),color)
        d.rectangle((x+60,y-23,x+72,y),color)
        d.rectangle((x,y,x+84,y+6),'#392e49')
        for b in range(y+16,321,32):
            for a in range(x+9,x+80,26):
                d.rectangle((a,b,a+12,b+20),rng.choice([ink,ink,gold]))
                d.line((a,b+8,a+12,b+8),color,2)
                d.line((a-2,b+21,a+14,b+21),'#e49373',2)
        d.rectangle((x,339,x+84,370),ink)
        for a in range(x+6,x+80,19):
            d.rectangle((a,347,a+12,365),'#ffbd70')
    d.rectangle((0,370,1280,420),'#322e49')
    # Cast iron arch, lattice and three lantern standards
    def deck(x):
        return 302+103*((x-649)/575)**2
    for x in range(74,1225,10):
        y = deck(x)
        d.line((x,y-36,x,y+14),cream,2)
        d.line((x,y+5,x+10,deck(x+10)+19),cream,2)
    for offset,width,color in [(10,28,ink),(0,6,cream),(21,4,cream),(-36,4,cream),(-29,2,cream)]:
        d.line([(x,deck(x)+offset) for x in range(74,1225)],color,width)
    for x in [309,649,989]:
        y = deck(x)
        d.arc((x-24,y-99,x+24,y-49),180,360,cream,4)
        for a in [x-24,x+24]:
            d.line((a,y-74,a,y),cream,4)
        for a,b in [(x,y-109),(x-22,y-94),(x+22,y-94)]:
            d.ellipse((a-6,b-8,a+6,b+6),'#fff7da',ink,2)
    for x in [0,1218]:
        d.rectangle((x,366,x+72,420),ink)
    d.rectangle((0,420,1280,555),'#354366')
    for _ in range(2100):
        x,y = rng.randrange(1280),rng.randrange(420,554)
        c = rng.choice(['#575277','#202f50','#996077'])
        if abs(x-830)<rng.randrange(120):
            c = rng.choice([gold,'#f77c64'])
        d.line((x,y,x+rng.randrange(4,45),y),c,2)
    d.rectangle((0,550,1280,720),'#283349')
    for y in range(550,720,34):
        d.line((0,y,1280,y),ink,2)
        for x in range(y%120,1280,120):
            d.line((x,y,x-13,y+34),ink,2)
    for x in range(0,1281,80):
        d.rectangle((x-4,478,x+4,553),ink)
        d.ellipse((x-6,471,x+6,484),ink)
    for y in [485,522]:
        d.line((0,y,1280,y),ink,6)
    d.rectangle((84,62,99,555),ink)
    d.rounded_rectangle((36,89,305,166),9,ink,cream,3)
    label(170,112,'BAILE ÁTHA CLIATH',17)
    label(170,141,'ASTON QUAY   D2',23)


def patrol(x,floor,t,paint):
    # Solve two equal leg links from planted ankle to bobbing hip.
    phase = t % 1
    hip = floor-123+3*cos(4*pi*phase)
    d.ellipse((x-84,floor-7,x+68,floor+8),ink)
    def segment(a,b,w,c):
        d.line([a,b],ink,w+6)
        d.line([a,b],c,w)
        for u,v in [a,b]:
            d.ellipse((u-w/2,v-w/2,u+w/2,v+w/2),c)
    for far in [True,False]:
        p = (phase+.5*far)%1
        lift = max(0,-sin(2*pi*p))
        dx = 42-168*p if p<.5 else -42*cos(2*pi*(p-.5))
        ax,ay = x+dx,floor-13-25*lift
        dy = ay-hip
        k = sqrt(max(0,(61/hypot(dx,dy))**2-.25))
        knee = (x+dx/2+dy*k,hip+dy/2-dx*k)
        c = '#3a5061' if far else paint
        segment((x,hip),knee,26,c)
        segment(knee,(ax,ay),19,c)
        d.rounded_rectangle((ax-13,ay-5,ax+26,ay+13),6,ink)
        d.line((ax-8,ay+8,ax+21,ay+8),c,3)
        if far:
            segment((x,hip-58),(x+35*cos(2*pi*phase)+15,hip+24),18,c)
    d.rounded_rectangle((x-44,hip-76,x-17,hip-9),8,ink)
    d.rectangle((x-40,hip-64,x-34,hip-31),gold)
    d.rounded_rectangle((x-24,hip-86,x+30,hip+5),14,ink)
    d.polygon([(x-20,hip-74),(x+24,hip-79),(x+34,hip-49),
               (x+19,hip-24),(x-18,hip-32)],paint)
    d.line((x-12,hip-14,x+23,hip-14),gold,6)
    # Amber bubble visor and side comm unit
    h = hip-103+3*sin(t*3)
    d.rounded_rectangle((x-21,h-30,x+34,h+22),18,paint,ink,4)
    d.rounded_rectangle((x+2,h-19,x+39,h+12),12,ink)
    d.rounded_rectangle((x+9,h-15,x+36,h+5),9,gold)
    d.line((x+17,h-12,x+30,h-12),cream,4)
    d.ellipse((x-17,h-10,x+3,h+10),ink,cream,2)
    d.line((x-13,h-8,x-18,h-46),ink,3)
    swing = -cos(2*pi*phase)
    elbow = (x-15+23*swing,hip-20)
    segment((x-9,hip-62),elbow,23,paint)
    segment(elbow,(x+46*swing,hip+17-9*abs(swing)),17,'#516579')
    d.ellipse((x-27,hip-80,x+8,hip-45),paint,ink,3)
    d.line((x-19,hip-62,x,hip-62),cream,5)


def render(full):
    global d
    backdrop()
    height,seconds = (720,10) if full else (480,3)
    with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
                           '-s','1280x720','-r','24','-i','-', '-vf',f'scale=-2:{height}',
                           '-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',
                           f'dublin-{height}.mp4'],stdin=subprocess.PIPE) as proc:
        for i in range(seconds*24):
            t = i/24
            frame = canvas.copy()
            d = ImageDraw.Draw(frame)
            for j in range(75):
                a = (173*j+19*t)%1280
                b = 425+j*37%116
                d.line((a,b,a+15+9*sin(j+t*4),b),'#ffcd91' if abs(a-835)<90 else '#887698',2)
            for j in range(5):
                a,b = 1120-63*t+j*32,55+18*sin(j*4+t)
                wing = 7*sin(t*6+j)
                d.line([(a-11,b-wing),(a,b+3),(a+11,b-wing)],ink,2)
            patrol(385+79*t,608,t*79/168,'#329497')
            patrol(170+84*t,669,t*.5+.32,'#df6539')
            proc.stdin.write(frame.tobytes())
    return proc.returncode


if __name__ == '__main__':
    sys.exit(render('--full' in sys.argv))
