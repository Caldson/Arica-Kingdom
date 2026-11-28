"""Isolated renderer probe: one box, one ground, known camera."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import moderngl
import moderngl_window as mglw
import numpy as np

from arica.city import Builder, City, CITY_FMT, CITY_ATTRS
from arica.gfx import Camera, Gfx


class Probe(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "probe"
    window_size = (1280, 720)
    vsync = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.gfx = Gfx(self.ctx, self.wnd.width, self.wnd.height)
        self.gfx.fog_density = 0.0015
        b = Builder()
        b.building(0, 0, 20, 20, 20, 0, (0.9, 0.4, 0.35), 0.8, seed=3.0)
        b.box_i(30, 0, 0, 6, 12, 6, (0.3, 0.8, 0.4))
        b.cyl_i(-20, 0, 10, 2, 15, 2, (0.8, 0.8, 0.9))
        arrays = b.arrays()
        self.vaos = {}
        for key, data in arrays.items():
            if len(data) == 0:
                continue
            prog, geom, fmt, attrs, gf, ga = City._type_spec(key)
            vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
            self.vaos[key] = (vao, ibo, n, prog)
        self.cam = Camera(1280, 720)
        self.cam.pos = np.array([0, 18, -70], "f4")
        self.cam.target = np.array([0, 6, 0], "f4")
        self.cam.fov = 60
        self.cam.update()
        self.frames = 0
        print("arrays:", {k: len(v) for k, v in arrays.items()})

    def on_render(self, t, ft):
        g = self.gfx
        g.time = t
        g.bind_scene()
        g.draw_sky(self.cam)
        g._last_cam = self.cam
        g.draw_ground()
        for key in ("road", "city", "prop_cube", "prop_cyl", "prop_cone"):
            if key not in self.vaos:
                continue
            vao, ibo, n, prog = self.vaos[key]
            g._common(g.programs[prog], self.cam)
            geom = {"city": "cube", "prop_cube": "cube", "prop_cyl": "cyl", "prop_cone": "cone", "road": "quad", "glow": "quad"}[key]
            vao.render(moderngl.TRIANGLES, vertices=g.geo_verts[geom], instances=n)
        g.render_post(1.2, 1.0)
        self.frames += 1
        if self.frames > 10:
            from PIL import Image
            data = self.ctx.screen.read(components=3, alignment=1)
            img = Image.frombytes("RGB", (self.wnd.width, self.wnd.height), data).transpose(Image.FLIP_TOP_BOTTOM)
            img.save("shots/probe.png")
            print("saved probe")
            self.wnd.close()


if __name__ == "__main__":
    import sys as _s
    _s.argv = [_s.argv[0], "--backend", "pyglet"]
    mglw.run_window_config(Probe, args=None)
