"""Offscreen OpenGL renderer. Render live geometry twice for planar reflections."""

from math import cos, sin
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageFilter

from geometry import Mesh, armour, set_dressing
from motion import assets, ease, pose

here = Path(__file__).parent
screen = """
void main(){
    vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);
    gl_Position=vec4(p,1.,1.);
}
"""


class Camera:
    def __init__(self, width=1280, height=720):
        ctx = self.ctx = gl.create_standalone_context(backend="egl")

        def source(name):
            return (here / name).read_text()

        common = "#version 330\n" + source("camera.glsl")
        self.surface = ctx.program(
            vertex_shader=common + source("rig.vert"),
            fragment_shader=common + source("surface.frag"),
        )
        self.back = ctx.program(
            vertex_shader=common + screen, fragment_shader=common + source("scene.frag")
        )
        self.finish = ctx.program(
            vertex_shader=common + screen,
            fragment_shader=common + source("finish.frag"),
        )
        self.post = ctx.vertex_array(self.finish, [])
        self.textures = []
        for i, path in enumerate(["bank.png", "diff.jpg", "nor_gl.jpg", "rough.jpg"]):
            im = Image.open(assets / path).convert("RGB")
            if i == 0:
                im = im.filter(ImageFilter.GaussianBlur(1.32)).transpose(
                    Image.Transpose.FLIP_TOP_BOTTOM
                )
            texture = ctx.texture(im.size, 3, im.tobytes())
            texture.build_mipmaps()
            texture.use(i)
            self.textures.append(texture)
        mesh = Mesh()
        armour(mesh, 0)
        armour(mesh, 15)
        set_dressing(mesh)
        vbo = ctx.buffer(mesh.pack())
        self.actors = ctx.vertex_array(
            self.surface,
            [(vbo, "3f 3f 1f 1f", "position", "normal", "material", "bone")],
        )
        self.bg = ctx.vertex_array(self.back, [])
        self.size = width, height
        self.ref = ctx.texture((width // 2, height // 2), 4)
        self.ref.repeat_x = self.ref.repeat_y = False
        self.refbo = ctx.framebuffer(self.ref, ctx.depth_renderbuffer(self.ref.size))
        self.output = ctx.simple_framebuffer(self.size)
        self.color = ctx.texture(self.size, 4)
        self.color.repeat_x = self.color.repeat_y = False
        self.depth = ctx.depth_texture(self.size)
        self.depth.compare_func = ""
        self.pre = ctx.framebuffer(self.color, self.depth)
        self.finish["pixels"] = self.size
        self.finish["frame"] = 5
        self.finish["zbuf"] = 6
        self.surface["dirt"] = 2
        for i, name in enumerate(
            ["bank", "paving", "bumpTex", "roughTex", "reflection"]
        ):
            self.back[name] = i
        self.back["pixels"] = self.size

    def render(self, t):
        ctx = self.ctx
        bones, feet = pose(t)
        self.surface["bones"].write(bones.transpose(0, 2, 1).astype("f").tobytes())
        self.back["feet"].write(np.array(feet, dtype="f").tobytes())
        self.back["time"] = t
        pan = 0.668 + 0.029 * sin(0.54 * t) - 0.059 * ease(5.0, 9.0, t)
        self.eye = (
            1.76 + 1.106 * t,
            -3.48 + 0.165 * sin(0.66 * t),
            1.04 + 0.029 * cos(1.7 * t),
        )
        for p in (self.surface, self.back, self.finish):
            p["eye"] = self.eye
            p["facing"] = (-sin(pan), cos(pan))
            p["lens"] = 0.654 + 0.025 * sin(0.83 * t)
            p["horizon"] = 0.47 + 0.005 * sin(1.2 * t)
        self.refbo.use()
        ctx.clear(0, 0, 0, 0)
        ctx.enable(gl.DEPTH_TEST)
        self.surface["mirror"] = -1.0
        self.actors.render()
        self.pre.use()
        ctx.clear()
        ctx.disable(gl.DEPTH_TEST)
        self.ref.use(4)
        self.bg.render(vertices=3)
        ctx.enable(gl.DEPTH_TEST)
        self.surface["mirror"] = 1.0
        self.actors.render()
        self.output.use()
        ctx.disable(gl.DEPTH_TEST)
        self.color.build_mipmaps(max_level=6)
        self.color.use(5)
        self.depth.use(6)
        self.finish["time"] = t
        self.post.render(vertices=3)
        return Image.frombytes(
            "RGB", self.size, self.output.read(), "raw", "RGB", 0, -1
        )
