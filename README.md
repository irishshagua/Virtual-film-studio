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
