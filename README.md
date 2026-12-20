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

## Merchant’s Arch • rain patrol

Two original armoured scouts, rendered as a 32-frame upper-body walk cycle
using Blender 4.3 Cycles. The camera tracks across a still plate. Rain and
stereo ambience are procedural. The same stride is staggered and mirrored
for the second scout.

Photograph and environment lighting from
[Rainy day at Merchant's Arch, Temple Bar, Dublin](https://commons.wikimedia.org/wiki/File:Rainy_day_at_Merchant%27s_Arch%2C_Temple_Bar%2C_Dublin.jpg)
by David Kernan, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Cropped, filtered and composited with CGI. Preserve this credit when sharing.
The MP4 comment also includes attribution.

From this directory with a writable parent, run the following in sequence.
The parent directory holds the photograph, intermediate frames and rain.wav.

```sh
curl -fL 'https://upload.wikimedia.org/wikipedia/commons/0/09/Rainy_day_at_Merchant%27s_Arch%2C_Temple_Bar%2C_Dublin.jpg' -o ../arch.jpg
echo '384c057bd1e5bb914232ef8caa010aa49d77eabb7d5dd4584c15d07977559f70  ../arch.jpg' | sha256sum -c -
mkdir -p ../frames
blender -b -t 3 --python-exit-code 1 -P armour.py
python rain.py
python rain.py --full
python check_arch.py
```

## Quayside • Docklands patrol

[Build the 3D tracking shot](docklands/README.md) using the Smart Dublin
Docklands model and retargeted walking motion. The external datasets
carry non-commercial restrictions. Review the asset notes before use.
