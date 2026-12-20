# Virtual Film Studio

Meridian is a silent procedural CGI shot of a three-ring accelerator striking a planet.
It uses seeded noise, spherical shading and additive compositing. No external assets are required.

Install Python 3, NumPy, Pillow 9.1+ and FFmpeg with libx264 and ffprobe on PATH.

```sh
python render.py         # meridian-480.mp4, 3 seconds
python render.py --full  # meridian-720.mp4, 10 seconds
python verify.py         # decode and check both outputs
```

Each render replaces the corresponding output in the current directory.

## Liffey Patrol

A stylised Dublin sunset with two original patrol officers walking along Aston Quay.
Uses the same dependencies plus the DejaVu Sans Bold font.

Run `python dublin.py` for a 3-second preview or `python dublin.py --full`
for the 10-second cut. Both write silent 24 fps MP4 files named by height.
