"""Render one stride as transparent layers in Blender 4.3."""
import bpy as b
from math import sin, cos, pi
from pathlib import Path
from mathutils import Vector

root = Path(__file__).resolve().parent.parent
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = 5
s.cycles.max_bounces = 2
s.cycles.use_denoising = False
s.render.film_transparent = True
s.render.resolution_x = 540
s.render.resolution_y = 840
s.render.resolution_percentage = 100
s.world = b.data.worlds.new('Alley')
s.world.use_nodes = True
tree = s.world.node_tree
env = tree.nodes.new('ShaderNodeTexEnvironment')
env.image = b.data.images.load(str(root/'arch.jpg'))
env.image.scale(512,768)
s.render.use_persistent_data = True
s.world.cycles.sampling_method = "NONE"
bg = tree.nodes.get('Background')
tree.links.new(env.outputs[0],bg.inputs[0])
bg.inputs[1].default_value = 2.4


def finish(name, rgb, metal=.3, rough=.35):
    m = b.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*rgb,1)
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = rough
    noise = t.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 85
    bump = t.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .18
    bump.inputs['Distance'].default_value = .0008
    t.links.new(noise.outputs[0],bump.inputs['Height'])
    t.links.new(bump.outputs[0],bs.inputs['Normal'])
    return m


shell = finish('Titanium',(.33,.39,.39),.52)
edge = finish('Trim',(.09,.112,.12),.65)
rubber = finish('Seals',(.011,.016,.02),0,.6)
glass = finish('Polarised',(.055,.105,.136),.86,.13)
stripe = finish('Rescue',(.78,.175,.026))
led = finish('Locator',(.2,.8,1))
led.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value = (.22,2,3,1)


def group(parent, pos):
    obj = b.data.objects.new('Joint',None)
    s.collection.objects.link(obj)
    obj.parent = parent
    obj.location = pos
    return obj


def part(parent,pos,size,mat,r=.01,angle=0):
    if r:
        b.ops.mesh.primitive_cube_add(size=1)
    else:
        b.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=.5)
        b.ops.object.shade_smooth()
    o = b.context.object
    o.dimensions = size
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if r:
        mod = o.modifiers.new('Machined','BEVEL')
        mod.width = r
        mod.segments = 4
        mod.harden_normals = True
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    o.data.materials.append(mat)
    o.parent = parent
    o.location = pos
    o.rotation_euler.y = angle
    return o


body = group(None,(0,0,0))
head = group(body,(0,0,.24))
part(body,(0,0,-.25),(.44,.29,.69),rubber,0)
part(body,(0,.15,-.21),(.49,.22,.59),edge,.056)
part(body,(0,0,.06),(.26,.26,.23),rubber,0)
for i in range(5):
    part(body,(0,0,.032+i*.014),(.29,.26,.012),edge,.005)
part(head,(0,0,.01),(.294,.332,.338),shell,0)
part(head,(0,-.081,.002),(.293,.26,.25),rubber,0)
part(head,(0,-.098,.009),(.284,.252,.225),glass,0)
part(head,(0,-.064,.114),(.264,.21,.045),shell,.021)
part(head,(0,-.115,-.105),(.205,.132,.082),edge,.032)
for i in range(5):
    part(head,(0,-.182,-.12+i*.009),(.091,.009,.005),rubber,.002)
arms = []
for k in [-1,1]:
    part(head,(k*.144,0,0),(.049,.132,.177),edge,.023)
    part(head,(k*.161,-.012,0),(.028,.097,.12),shell,.013)
    part(head,(k*.144,-.062,.003),(.019,.013,.067),stripe,.006)
    part(head,(k*.111,-.141,-.07),(.037,.045,.086),shell,.017,k*.36)
    part(head,(k*.11,-.167,-.053),(.018,.006,.009),led,.002)
    part(body,(k*.122,-.126,-.116),(.223,.118,.218),shell,.04,-k*.17)
    part(body,(k*.18,-.116,-.021),(.075,.078,.199),edge,.023,-k*.28)
    part(body,(k*.18,-.16,-.022),(.056,.013,.073),rubber,.005)
    for i in range(3):
        part(body,(k*.17,-.172,-.04+i*.017),(.054,.01,.006),shell,.002)
    arm = group(body,(k*.289,0,-.085))
    arms.append((k,arm))
    part(arm,(0,0,-.133),(.17,.18,.423),rubber,0)
    part(arm,(0,0,-.018),(.195,.232,.207),shell,.066,k*.1)
    part(arm,(0,-.113,-.013),(.108,.012,.026),stripe,.005)
    part(arm,(0,0,-.216),(.164,.181,.113),edge,.032)
    fore = group(arm,(0,0,-.314))
    fore.rotation_euler.x = -.52
    part(fore,(0,0,-.12),(.143,.158,.285),shell,.041)
    part(fore,(0,0,-.26),(.14,.155,.05),edge)
    part(fore,(0,0,-.358),(.129,.143,.216),rubber,0)
    for j in range(3):
        part(body,(k*(.062+j*.062),-.159,-.458),(.057,.098,.126),edge)
        part(body,(k*(.062+j*.062),-.21,-.43),(.05,.009,.04),rubber,.004)
for i in range(3):
    part(body,(0,-.11,-.234-i*.066),(.36-i*.02,.115,.08),edge,.019)
part(body,(0,-.181,-.123),(.113,.066,.136),rubber,.013)
part(body,(0,-.215,-.112),(.083,.012,.076),edge,.005)
for i in range(3):
    part(body,(-.025+i*.018,-.224,-.096),(.012,.006,.007),led,.002)
part(body,(-.217,.16,.13),(.008,.008,.42),edge,.003)


def aim(o):
    o.rotation_euler = (Vector((0,0,-.1))-o.location).to_track_quat('-Z','Y').to_euler()


for pos,col,power in [((-2,-2,4),(.68,.84,1),280),((2,.9,1.4),(1,.42,.18),145),
                      ((0,1.5,3),(.46,.79,1),290)]:
    b.ops.object.light_add(type='AREA',location=pos)
    lamp = b.context.object
    lamp.data.energy = power
    lamp.data.color = col
    lamp.data.size = 2
    aim(lamp)
b.ops.object.camera_add(location=(0,-4,.09))
s.camera = b.context.object
aim(s.camera)
s.camera.data.lens = 95
for i in range(32):
    p = 2*pi*i/32
    body.location = (.027*sin(p),0,.022*cos(2*p))
    body.rotation_euler = (.055,.029*sin(p),.135*cos(p))
    head.rotation_euler = (.035*cos(2*p),-.02*sin(p),-.22-.13*cos(p))
    for k,arm in arms:
        arm.rotation_euler.x = k*.45*cos(p)+.1
    s.render.filepath = str(root/'frames'/f'{i:02}.png')
    b.ops.render.render(write_still=True)
