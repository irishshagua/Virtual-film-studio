"""Bake the distant bank, bridge and skyline once. Blender 4.3 Cycles."""

import random
from pathlib import Path

import bpy as b
from mathutils import Vector

base = Path(__file__).resolve().parents[2]
s = b.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 12
s.cycles.use_denoising = False
s.cycles.max_bounces = 3
s.cycles.transparent_max_bounces = 6
s.cycles.sample_clamp_indirect = 3
s.render.resolution_x = 2400
s.render.resolution_y = 1300
s.render.resolution_percentage = 100
s.world = b.data.worlds.new("Quays")
s.world.use_nodes = True
t = s.world.node_tree
env = t.nodes.new("ShaderNodeTexEnvironment")
env.image = b.data.images.load(str(base / "sky.hdr"))
bg = t.nodes.get("Background")
t.links.new(env.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 0.38
s.world.cycles.sample_map_resolution = 512
for o in s.objects:
    o.hide_render = o.name not in {
        "Macken Bridge",
        "Con Centre",
        "Canopy",
        "Canopy001",
        "North_Wall_Quay_Rail",
        "BLock_",
        "Layer_Facemapping_03",
        "Quay_Wall_01",
        "Water_Large Bump",
        "Walls",
        "Shape002",
        "Layer:G902CANAL",
        "Water_Canal",
    }

b.ops.object.light_add(type="SUN")
sun = b.context.object
sun.rotation_euler = Vector((0.9, -0.35, -0.24)).to_track_quat("-Z", "Y").to_euler()
sun.data.energy = 1.6
sun.data.color = (1, 0.56, 0.31)
sun.data.angle = 0.095
b.ops.object.camera_add()
cam = b.context.object
s.camera = cam
cam.data.clip_end = 2100
cam.location = (-42, 195.6, 4.43)
cam.data.lens = 17.92
cam.rotation_euler = Vector((-100, 143.4, 0)).to_track_quat("-Z", "Y").to_euler()


def mat(name, c, power=0):
    m = b.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Emission Color"].default_value = (*c, 1)
    p.inputs["Emission Strength"].default_value = power
    return m


# Simple offices complete the missing far bank beyond the survey boundary.
rng = random.Random(44)
palette = [
    mat("Concrete", c)
    for c in [(0.21, 0.18, 0.16), (0.31, 0.28, 0.24), (0.08, 0.14, 0.17)]
]
palette += [
    mat("Window", (0.028, 0.06, 0.085)),
    mat("Warm", (1, 0.48, 0.14), 4),
    mat("Cool", (0.43, 0.64, 0.92), 1.6),
    mat("Quay lamp", (1, 0.35, 0.06), 24),
]
verts, faces, slots = [], [], []


def box(x, y, z, w, d, h, k):
    n = len(verts)
    verts.extend(
        (x + a * w / 2, y + c * d / 2, z + e * h / 2)
        for e in (-1, 1)
        for a, c in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    )
    for f in [
        (3, 2, 1, 0),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]:
        faces.append([n + j for j in f])
        slots.append(k)


for x in range(-530, -129, 26):
    y = 410 - 0.12 * x + rng.uniform(-15, 12)
    h = rng.randrange(21, 46)
    box(x, y, h / 2, 25, 32, h, rng.randrange(3))
    for z in range(5, h - 1, 4):
        for j in range(9):
            box(
                x - 11 + j * 2.7,
                y - 16.2,
                z,
                2.06,
                0.55,
                1.8,
                rng.choices([3, 4, 5], [87, 10, 3])[0],
            )
    box(x + 3, y, h + 1, 11, 11, 2, 3)
for x in range(-470, 120, 8):
    y = 323 - 0.143 * x
    box(x, y, 5.7, 0.11, 0.11, 5.8, 3)
    box(x, y, 8.65, 0.53, 0.45, 0.32, 6)
    box(x + 3, y, 3.8, 0.22, 0.2, 0.2, 4)
for z in range(11, 44, 5):
    for x in range(-90, -32, 3):
        if -81 < x < -43 or rng.random() < 0.58:
            continue
        box(x, 370, z, 1.14, 0.15, 0.98, 4)
mesh = b.data.meshes.new("Distant lights")
mesh.from_pydata(verts, [], faces)
for m in palette:
    mesh.materials.append(m)
mesh.polygons.foreach_set("material_index", slots)
s.collection.objects.link(b.data.objects.new("Infill", mesh))
s.render.filepath = str(base / "bank.png")
b.ops.render.render(write_still=True)
