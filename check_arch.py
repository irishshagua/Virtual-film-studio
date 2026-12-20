"""Decode each movie and check motion, duration, sound and attribution."""
import json
import subprocess
import numpy as np

for width,height,seconds in [(854,480,3),(1280,720,10)]:
    path = f'arch-{height}.mp4'
    data = json.loads(subprocess.check_output([
        'ffprobe','-v','error','-show_format','-show_streams','-of','json',path]))
    video,audio = data['streams']
    assert video['codec_name'] == 'h264'
    assert (video['width'],video['height']) == (width,height)
    assert float(video['duration']) == seconds
    assert audio['channels'] == 2 and audio['codec_name'] == 'aac'
    assert 'David Kernan' in data['format']['tags']['comment']
    decode = ['ffmpeg','-v','error','-xerror','-i',path]
    raw = subprocess.check_output(decode+['-vf','scale=128:72','-pix_fmt','gray','-f','rawvideo','-'])
    frames = np.frombuffer(raw,'uint8').reshape(seconds*24,72,128)
    assert np.abs(np.diff(frames.astype(float),axis=0)).mean(axis=(1,2)).min() > .1
    pcm = np.frombuffer(subprocess.check_output(decode+['-f','f32le','-']),'<f4')
    assert .001 < pcm.std() < .15 and abs(pcm).max() < 1
    print(path,len(frames),'frames verified, audio RMS',pcm.std())
