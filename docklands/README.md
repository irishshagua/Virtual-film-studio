# Quayside

A ten-second tracking shot along the Liffey. The rear scout stops for a radio
check as the lead scout turns to look back. A two-second preview tests the walk.

## Build a private, non-commercial study

Tested with Python 3.12, Blender 4.3.2, Mesa EGL (llvmpipe), FFmpeg with libx264,
and ffprobe. Use a disposable workspace with a writable directory above the
repository. That parent holds the large assets, intermediate files and videos.
Choose an empty parent for a fresh checkout. Rendering replaces the previous
outputs and shared audio, so run the two renders sequentially.

From the repository root in an isolated Python environment, run

```sh
python -m pip install -r docklands/requirements.txt
python docklands/fetch.py
blender -b -t 3 --python-exit-code 1 -P docklands/import_city.py
blender -b ../dock/map.blend -t 3 --python-exit-code 1 -P docklands/skyline.py
python docklands/film.py
python docklands/check.py 480
```

Inspect `../Quayside-480.mp4` before scaling up. Keep the saved city and
`../bank.png` to skip the Blender steps on subsequent runs.

```sh
python docklands/film.py --full
python docklands/check.py 480 720
```

The full output is `../Quayside-720.mp4`, 1280 × 720, 24 fps, H.264 with AAC.
The checker decodes both streams, checks for frozen frames and tests that
both scouts keep a supporting foot down and their flat boots planted.
These are kinematic checks on the rig. They cannot rule out every visual
intersection between pieces of armour.

## Wide approach cut

After preparing the same Blender background and motion assets, run

```sh
python docklands/film.py --push
python docklands/check.py --push 480
python docklands/film.py --push --full
python docklands/check.py --push 480 720
```

This writes `../Quayside-Approach-480.mp4` and `../Quayside-Approach-720.mp4`
and preserves the original tracking shot. The camera starts high above the
street side of the quay, moves closer and descends, then follows the lead
scout. The same path controls stereo position and distance for the footsteps.
The approach check projects both meshes at each frame and tests framing and
the change in subject size. It does not detect occlusion by scenery.

## Rendering

- Blender Cycles renders the far bank and Samuel Beckett Bridge once. Selected
  buildings and the quay use artistic infill where the dataset lacks detail.
  This background projection suits the short lateral camera move. Substantial
  camera changes need a new background render.
- ModernGL renders original jointed 3D figures, lamps and railings into a
  reflection buffer and the main view every frame. Shaders add wet paving,
  surface distortion, contact shadows, depth shading and lamp glow.
- The BVH reader reconstructs joint positions using the source ZXY rotations.
  Four strides form a loop. The rigs have different timing, head turns and
  upper-body gestures. Feet lock in world space during stance.
- Stereo rain, traffic, radio chirps and boot impacts are synthesised in code.
  No AI concept image or earlier movie is an input to the render.

## Asset credits and limitations

Only project code and documentation are committed. The scripts fetch and
verify the following external assets by SHA-256.

- Smart Dublin / Dublin City Council, [3D Data Model Resources for Dublin
  Docklands SDZ](https://data.smartdublin.ie/dataset/3d-data-hack-dublin-resources).
  Reduced texture resolutions, selected meshes, new camera and lighting,
  approximate offices and lit windows. The provider description gives
  [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), the catalogue
  field points to BY-NC 2.0 and the [national catalogue](https://data.gov.ie/dataset/3d-data-hack-dublin-resources)
  lists BY-NC-ND 4.0. Keep this study private and non-commercial until the
  provider clarifies the permitted distribution of adaptations.
- Bandai Namco Research Inc., [Motiondataset 1](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset),
  `dataset-1_walk_normal_001.bvh`, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
  Retargeted, looped and edited as described above. See Kobayashi et al.
  (2023), [Motion Capture Dataset for Practical Use of AI-based Motion Editing
  and Stylization](https://arxiv.org/abs/2306.08861).
- Poly Haven, [Kloofendal 48d Partly Cloudy Pure Sky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)
  and [Precast Stone Paving](https://polyhaven.com/a/precast_stone_paving),
  [CC0](https://polyhaven.com/license).
