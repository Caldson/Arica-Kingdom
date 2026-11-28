"""Minimal UI text probe."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import numpy as np
import moderngl_window as mglw
from PIL import Image

from arica.gfx import Gfx
from arica.text import UIRenderer


class Probe(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "text"
    window_size = (640, 360)
    vsync = False

    def __init__(self, **kw):
        super().__init__(**kw)
        self.gfx = Gfx(self.ctx, 640, 360)
        self.ui = UIRenderer(self.gfx)
        self.ui.resize(640, 360)
        self.frames = 0

    def on_render(self, t, ft):
        g = self.gfx
        g.bind_scene()
        self.ctx.clear(0.1, 0.12, 0.16, 1.0)
        g.render_post(1.0, 1.0)
        ui = self.ui
        ui.begin()
        ui.text("开始游戏", 80, 80, 16, (1, 1, 0, 1), shadow=False)
        ui.text("开始游戏", 80, 140, 26, (0, 1, 0, 1), shadow=False)
        ui.text("开始游戏", 80, 220, 32, (1, 0, 1, 1), shadow=False)
        print("quads", ui.text_n, [round(float(v), 1) for v in ui.text_arr["rect"][ui.text_n - 1]])
        ui.flush()
        self.frames += 1
        if self.frames == 3:
            data = self.ctx.screen.read(components=3, alignment=1)
            Image.frombytes("RGB", (640, 360), data).transpose(Image.FLIP_TOP_BOTTOM).save("shots/text_probe.png")
            print("saved")
            self.wnd.close()


if __name__ == "__main__":
    sys.argv = [sys.argv[0], "--backend", "pyglet"]
    mglw.run_window_config(Probe, args=None)
