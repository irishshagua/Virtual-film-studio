"""Meridian — procedural orbital cannon shot. Coordinates use a 720-line canvas."""
import math
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H = 1280, 720
rng = np.random.default_rng(42)
rand = random.Random(42)
y, x = np.mgrid[:H, :W].astype('f')


def turbulence():
    field = 0
    for i in range(8):
        size = 5 * 2**i
        tile = Image.fromarray(rng.standard_normal((size, size*2)).astype('f'))
        field += np.asarray(tile.resize((W,H), Image.Resampling.BICUBIC)) * .68**i
    return field


def world():
    dust = np.maximum(0, turbulence()+1)**2 * np.exp(-((y+.44*x-650)/200)**2)
    sky = np.array([3,5,15]) + dust[...,None]*[2,1.4,3.8]
    u,v = (x-1110)/266, (y-404)/266
    r = np.hypot(u,v)
    z = np.sqrt(np.maximum(0,1-r*r))
    sun = np.clip(-.78*u-.59*v+.12*z,0,1)
    land = np.clip((turbulence()-.45)*5,0,1)
    cloud = np.clip((turbulence()-.38)*.7,0,1)
    sea = [8,56,110]+land[...,None]*[70,52,-23]
    surface = sea*(1-cloud[...,None])+cloud[...,None]*[195,223,246]
    surface = surface*sun[...,None]**.75+[3,6,16]
    rim = np.exp(-abs(r-1)*23)*(.15+sun)
    rgb = np.where((r<1)[...,None],surface,sky)+rim[...,None]*[55,153,254]
    img = Image.fromarray(rgb.clip(0,255).astype('uint8'))
    d = ImageDraw.Draw(img)
    for _ in range(2700):
        a,b = rand.randrange(W),rand.randrange(H)
        if r[b,a]<1:
            continue
        c = int(35+210*rand.random()**5)
        d.point((a,b),(c,c,255 if c>180 else c+10))
        if c>237:
            d.line((a-2,b,a+2,b),'#909dbd')
            d.line((a,b-2,a,b+2),'white')
    return img


def orbit(cx, radius, angle):
    return (cx+.43*radius*math.cos(angle),320+radius*math.sin(angle))


def station():
    hull = Image.new('RGBA',(W,H))
    d = ImageDraw.Draw(hull)
    # Three offset annular accelerator stages with recessed copper tracks.
    for cx,R in [(63,268),(170,221),(263,172)]:
        for i in range(144):
            a = i*math.pi/72
            light = .12+.88*max(0,math.cos(a+1.12))
            for inner,outer,base in [(0.8,1,118),(.84,.92,32),(.94,.98,175),(.75,.79,76)]:
                value = int(base*light*rand.uniform(.65,1.2))
                color = (value,value+6,value+16)
                if inner==.75 and i%3:
                    color = '#ef9559'
                d.polygon([orbit(cx,R*s,a+t) for s,t in
                           [(inner,0),(outer,0),(outer,.042),(inner,.042)]],color)
            if i%12==0:
                p,q = orbit(cx,R*.89,a),orbit(cx+79,R*.73,a)
                for width,color in [(16,'#080e20'),(10,'#384557'),(3,'#9bafbf')]:
                    d.line([p,q],color,width)
                d.line([p,orbit(cx+28,R*.84,a)],'#ffb067',2)
    return hull


def flare(radius, color):
    yy,xx = np.mgrid[-radius:radius,-radius:radius]/radius
    f = np.maximum(0,1-np.hypot(xx,yy))
    glow = 1.6*f**4 + 3*f**22 + .7*f*np.exp(-abs(yy)*100)
    return Image.fromarray((glow[...,None]*color).clip(0,255).astype('uint8'))


sky, hull = world(), station()
cold, hot = flare(135,[55,230,255]), flare(290,[255,146,58])


def frame(t):
    img = sky.copy()
    shift = int(50*t)
    img.paste(hull,(shift,0),hull)
    fx = Image.new('RGB',img.size)
    d = ImageDraw.Draw(fx)
    origin = (425+shift,320)
    target = (880,382)
    charge = min(1,t/.39,max(0,(.81-t)*9))
    power = min(1,max(0,(t-.39)*32), max(0,(.79-t)*12))
    for i in range(8):
        p = orbit(263+shift,132,math.pi*i/4+t*1.6)
        end = tuple(a+(b-a)*charge for a,b in zip(p,origin))
        d.line([p,end],'#38cddd',1+int(charge*2))
        d.ellipse((p[0]-4,p[1]-4,p[0]+4,p[1]+4),'#bbffff')
    if power:
        reach = min(1,(t-.39)/.085)
        tip = tuple(a+(b-a)*reach for a,b in zip(origin,target))
        d.line([origin,tip],'#00aacc',int(17*power)+1)
        d.line([origin,tip],'white',int(7*power)+1)
    age = t-.475
    if age>0:
        radius = 420*age
        for i in range(170):
            angle = i*2.4
            dist = radius*(.25+.75*math.sin(i)**2)
            a,b = 880+dist*math.cos(angle),382+dist*math.sin(angle)
            d.line((a,b,a+(a-880)*.08,b+(b-382)*.08),'#ffa351',2)
        d.ellipse((880-radius,382-radius,880+radius,382+radius),
                  outline='#ff9852',width=2)
    for blur in (6,22):
        img = ImageChops.add(img,fx.filter(ImageFilter.GaussianBlur(blur)))
    img = ImageChops.add(img,fx)
    for pos,sprite,size in [(origin,cold,int(140*charge**2)),
                            (target,hot,int(290*min(1,max(0,age*28))*math.exp(-3*max(age,0))))]:
        if size:
            layer = Image.new('RGB',img.size)
            layer.paste(sprite.resize((2*size,2*size)),(pos[0]-size,pos[1]-size))
            img = ImageChops.add(img,layer)
    return img


if __name__ == '__main__':
    height,seconds = (720,10) if '--full' in sys.argv else (480,3)
    with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
                           '-s','1280x720','-r','24','-i','-', '-vf',f'scale=-2:{height}',
                           '-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',
                           '-movflags','+faststart',f'meridian-{height}.mp4'],stdin=subprocess.PIPE) as process:
        for n in range(seconds*24):
            process.stdin.write(frame(n/(seconds*24-1)).tobytes())
    sys.exit(process.returncode)
