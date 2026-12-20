"""Composite the Cycles patrol against the Merchant's Arch plate."""
from functools import lru_cache
from math import sin
from pathlib import Path
import random
import wave
import numpy as np
import subprocess
import sys
from PIL import Image, ImageFilter, ImageDraw, ImageOps

root = Path(__file__).resolve().parent.parent
credit = ("Rainy day at Merchant's Arch, Temple Bar, Dublin by David Kernan, "
          "https://commons.wikimedia.org/wiki/File:Rainy_day_at_Merchant%27s_Arch%2C_Temple_Bar%2C_Dublin.jpg "
          "CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ "
          "Cropped, filtered, animated and composited with original CGI.")
plate = Image.open(root/'arch.jpg').convert('RGB').resize((1560,2340))
plate = plate.filter(ImageFilter.GaussianBlur(1.45))
rng = random.Random(12)
drops = [(rng.randrange(1400),rng.randrange(800),rng.uniform(22,70)) for i in range(510)]


@lru_cache(None)
def layer(index):
    im = Image.open(root/'frames'/f'{index:02}.png').convert('RGBa')
    return im.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(.8)).convert('RGBA')


def frame(i):
    t = i/24
    x = int(110+7*t+3*sin(t*4))
    y = int(600+15*t+3*sin(t*9))
    shot = plate.crop((x,y,x+1280,y+720))
    for far in [True,False]:
        phase = i+13 if far else i
        suit = layer(phase%32)
        if far:
            suit = ImageOps.mirror(suit)
            h,cx,top = 690+22*t,426-14*t,324-11*t
        else:
            h,cx,top = 890+43*t,831+16*t,247-16*t
        w = round(h*540/840)
        suit = suit.resize((w,round(h)),Image.Resampling.BILINEAR)
        shot.paste(suit,(round(cx-w/2+4*sin(4*t)),round(top-.14*h+3*sin(t*9))),suit)
    draw = ImageDraw.Draw(shot,'RGBA')
    for a,b,v in drops:
        u = (a-i*v*.096)%1400
        z = (b+i*v)%800-45
        draw.line((u,z,u-v*.04,z+v*.45),(197,220,237,int(v*.59)))
    return shot


def rainfall(seconds):
    """Stereo rain bed and individual drops hitting metal awnings."""
    rate = 48000
    rng = np.random.default_rng(42)
    n = rate*seconds
    air = rng.normal(size=(n,2))
    audio = .008*air
    for width in [6,40,360]:
        for ch in range(2):
            audio[:,ch] += .017*np.convolve(air[:,ch],np.ones(width)/np.sqrt(width),'same')
    t = np.arange(2400)/rate
    for pos in rng.integers(0,n-len(t),seconds*130):
        freq = rng.uniform(600,6800)
        drop = np.sin(2*np.pi*freq*t)*np.exp(-t*rng.uniform(100,470))
        audio[pos:pos+len(t)] += drop[:,None]*rng.uniform(.003,.042,2)
    fade = np.linspace(0,1,9600)[:,None]
    audio[:len(fade)] *= fade
    audio[-len(fade):] *= fade[::-1]
    with wave.open(str(root/'rain.wav'),'wb') as sound:
        sound.setparams((2,2,rate,0,'NONE','NONE'))
        sound.writeframes((audio.clip(-1,1)*32767).astype('<i2').tobytes())


def main(full):
    height,seconds = (720,10) if full else (480,3)
    rainfall(seconds)
    with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
                           '-s','1280x720','-r','24','-i','-','-i',str(root/'rain.wav'),'-c:a','aac','-vf',f'scale=-2:{height}',
                           '-metadata','comment='+credit,'-c:v','libx264','-preset','veryfast',
                           '-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',
                           f'arch-{height}.mp4'],stdin=subprocess.PIPE) as proc:
        for i in range(seconds*24):
            proc.stdin.write(frame(i).tobytes())
    return proc.returncode


if __name__ == '__main__':
    sys.exit(main('--full' in sys.argv))
