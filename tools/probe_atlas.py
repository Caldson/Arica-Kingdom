"""Dump the glyph atlas for inspection."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import moderngl_window as mglw
from arica.text import TextAtlas


class Probe(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "atlas"
    window_size = (320, 240)

    def __init__(self, **kw):
        super().__init__(**kw)
        atlas = TextAtlas(self.ctx)
        for ch in "开始游戏：顶配↑↓ 米亚商店 画质 DLC 商店 0.1.0v $120.00":
            atlas.glyph(ch, 29, False)
        atlas.upload()
        atlas.img.crop((0, 0, 420, 200)).resize((840, 400), 0).save("shots/atlas.png")
        print("glyphs", len(atlas.glyphs))
        for ch in "开始游戏：顶配↑↓":
            print(ch, atlas.glyphs.get((ch, 29, False)))
        self.wnd.close()


if __name__ == "__main__":
    sys.argv = [sys.argv[0], "--backend", "pyglet"]
    mglw.run_window_config(Probe, args=None)
