import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import moderngl_window as mglw
from arica.text import TextAtlas
from PIL import Image


class Probe(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "atlas"
    window_size = (320, 240)

    def __init__(self, **kw):
        super().__init__(**kw)
        atlas = TextAtlas(self.ctx)
        out = Image.new("L", (4 * 24, 24), 0)
        for i, ch in enumerate("开始游戏"):
            g = atlas.glyph(ch, 16, False)
            print(ch, g)
            ax = int(g[0] * 2048) - 2
            ay = int(g[1] * 2048) - 2
            cell = atlas.img.crop((ax, ay, ax + 24, ay + 24))
            out.paste(cell, (i * 24, 0))
        out.resize((384, 96), Image.NEAREST).save("shots/glyphs.png")
        # also the whole top-left of atlas
        atlas.img.crop((560, 0, 900, 40)).resize((1020, 120), Image.NEAREST).save("shots/atlas_row.png")


if __name__ == "__main__":
    sys.argv = [sys.argv[0], "--backend", "pyglet"]
    mglw.run_window_config(Probe, args=None)
