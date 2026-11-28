"""Matrix/VAO diagnosis: identity VP, single cube at origin, then real camera."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import moderngl
import moderngl_window as mglw
import numpy as np

from arica import mathx as mx
from arica.city import Builder, City
from arica.gfx import Camera, Gfx


class Probe(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "probe2"
    window_size = (900, 600)
    vsync = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.gfx = Gfx(self.ctx, self.wnd.width, self.wnd.height)
        g = self.gfx
        g.fog_density = 0.0
        g.sun_dir = mx.normalize((0.4, 0.8, 0.5))
        g.sun_color = np.array([1.0, 1.0, 1.0], "f4")
        g.sky_ambient = np.array([0.4, 0.4, 0.4], "f4")
        g.ground_ambient = np.array([0.2, 0.2, 0.2], "f4")
        g.night = 0.0
        b = Builder()
        b.building(0, 0, 0.8, 0.8, 0.8, 0, (0.9, 0.3, 0.2), 0.0, seed=1.0)
        arrays = b.arrays()
        prog, geom, fmt, attrs, gf, ga = City._type_spec("city")
        self.vao, self.ibo, self.n = g.make_vao(prog, geom, arrays["city"].tobytes(), len(arrays["city"]), fmt, attrs, gf, ga)
        print("raw city floats:", np.frombuffer(arrays["city"].tobytes(), dtype="f4")[:20])
        print("vao vertices", self.vao.vertices, "instances", self.vao.instances)
        self.stage = 0
        self.frames = 0
        self.cam = Camera(900, 600)
        self.cam.pos = np.array([0, 1.6, -4], "f4")
        self.cam.target = np.array([0, 0.5, 0], "f4")
        self.cam.fov = 55
        self.cam.update()

    def on_render(self, t, ft):
        g = self.gfx
        g.scene_fbo.use()
        self.ctx.viewport = (0, 0, g.scene_size[0], g.scene_size[1])
        self.ctx.clear(0.05, 0.1, 0.15, 1.0)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.enable(moderngl.CULL_FACE)
        prog = g.programs["city"]
        g._common(prog, self.cam)
        if self.stage == 0:
            eye = np.eye(4, dtype="f4")
            prog["u_vp"].write(eye.tobytes(order="F"))
            txt = "identity"
        else:
            prog["u_vp"].write(self.cam.vp.astype("f4").tobytes(order="F"))
            txt = "camera"
        self.vao.render(moderngl.TRIANGLES, instances=self.n)
        g.render_post(1.0, 1.0)
        self.frames += 1
        if self.frames == 8 and self.stage == 0:
            from PIL import Image
            data = self.ctx.screen.read(components=3, alignment=1)
            Image.frombytes("RGB", (900, 600), data).transpose(Image.FLIP_TOP_BOTTOM).save("shots/probe_id.png")
            print("saved identity", txt, "cam pos", self.cam.pos, "vp", self.cam.vp[0])
        if self.frames == 16:
            from PIL import Image
            data = self.ctx.screen.read(components=3, alignment=1)
            Image.frombytes("RGB", (900, 600), data).transpose(Image.FLIP_TOP_BOTTOM).save("shots/probe_cam.png")
            print("saved camera")
            self.wnd.close()


if __name__ == "__main__":
    import sys as _s
    _s.argv = [_s.argv[0], "--backend", "pyglet"]
    mglw.run_window_config(Probe, args=None)
