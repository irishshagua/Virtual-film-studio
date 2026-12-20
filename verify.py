"""Decode both renders and verify frame counts, format and beam timing."""
import json
import subprocess

for width, height, seconds in [(854, 480, 3), (1280, 720, 10)]:
    path = f'meridian-{height}.mp4'
    stream = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', path
    ]))['streams'][0]
    assert (stream['width'], stream['height']) == (width, height)
    assert stream['codec_name'] == 'h264' and stream['pix_fmt'] == 'yuv420p'
    assert float(stream['duration']) == seconds
    pixels = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-xerror', '-i', path,
        '-vf', 'scale=128:72', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'
    ])
    count = seconds * 24
    assert len(pixels) == count * 128 * 72
    beam = pixels[35*128+65::128*72]
    assert beam[count//2] > max(beam[0], beam[-1]) + 100
    print(path, count, 'frames passed')
