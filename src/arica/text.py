"""Immediate-mode 2D UI: CJK-capable glyph atlas, rounded panels, text batching."""
from __future__ import annotations

import os

import moderngl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

F32 = np.float32

ATLAS_SIZE = 2048

_FONT_CANDIDATES = [
    (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc"),
    (r"C:\Windows\Fonts\msyh.ttf", r"C:\Windows\Fonts\msyhbd.ttf"),
    (r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\simhei.ttf"),
    (r"C:\Windows\Fonts\simsun.ttc", r"C:\Windows\Fonts\simsun.ttc"),
]


def find_fonts(bundle_dir: str | None = None):
    regular, bold = None, None
    if bundle_dir:
        for name in ("NotoSansSC-Regular.ttf", "msyh.ttc", "SourceHanSansSC-Regular.otf"):
            p = os.path.join(bundle_dir, name)
            if os.path.exists(p):
                regular = p
                break
    if regular is None:
        for reg, bd in _FONT_CANDIDATES:
            if os.path.exists(reg):
                regular = reg
                bold = bd if os.path.exists(bd) else reg
                break
    if regular is None:
        regular = bold = None
    return regular, bold or regular


class TextAtlas:
    def __init__(self, ctx, size=ATLAS_SIZE):
        self.ctx = ctx
        self.size = size
        self.img = Image.new("L", (size, size), 0)
        self.draw = ImageDraw.Draw(self.img)
        self.tex = ctx.texture((size, size), 1)
        self.tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.tex.repeat_x = False
        self.tex.repeat_y = False
        self.tex.build_mipmaps = False
        self.glyphs = {}
        self.fonts = {}
        self.pen_x = 1
        self.pen_y = 1
        self.row_h = 0
        self.dirty = True
        self.regular_path, self.bold_path = find_fonts()
        self.missing = False
        self.upload()

    def font(self, px: int, bold: bool):
        path = self.bold_path if bold else self.regular_path
        key = (path, px)
        f = self.fonts.get(key)
        if f is None:
            try:
                f = ImageFont.truetype(path, px) if path else ImageFont.load_default()
            except Exception:
                try:
                    f = ImageFont.load_default()
                except Exception:
                    f = None
            self.fonts[key] = f
        return f

    def _alloc(self, w, h):
        if self.pen_x + w + 2 >= self.size:
            self.pen_x = 1
            self.pen_y += self.row_h + 1
            self.row_h = 0
        if self.pen_y + h + 2 >= self.size:
            # atlas exhausted: wipe and rebuild lazily
            self.img = Image.new("L", (self.size, self.size), 0)
            self.draw = ImageDraw.Draw(self.img)
            self.glyphs.clear()
            self.pen_x = 1
            self.pen_y = 1
            self.row_h = 0
        x, y = self.pen_x, self.pen_y
        self.pen_x += w + 2
        self.row_h = max(self.row_h, h)
        return x, y

    def glyph(self, ch: str, px: int, bold: bool):
        key = (ch, px, bold)
        g = self.glyphs.get(key)
        if g is not None:
            return g
        font = self.font(px, bold)
        if font is None:
            return None
        try:
            advance = float(font.getlength(ch))
            bbox = font.getbbox(ch)
        except Exception:
            return None
        x0, y0, x1, y1 = bbox
        w = max(1, x1 - x0)
        h = max(1, y1 - y0)
        if w > self.size - 4 or h > self.size - 4:
            return None
        pad = 2
        cw, chh = w + pad * 2, h + pad * 2
        ax, ay = self._alloc(cw, chh)
        try:
            tile = Image.new("L", (cw, chh), 0)
            ImageDraw.Draw(tile).text((pad - x0, pad - y0), ch, font=font, fill=255)
            self.img.paste(tile, (ax, ay))
        except Exception:
            return None
        u0 = (ax + pad) / self.size
        v0 = (ay + pad) / self.size
        u1 = (ax + pad + w) / self.size
        v1 = (ay + pad + h) / self.size
        g = (u0, v0, u1, v1, float(x0), float(y0), float(w), float(h), advance)
        self.glyphs[key] = g
        self.dirty = True
        return g

    def upload(self):
        if not self.dirty:
            return
        self.dirty = False
        data = self.img.tobytes()
        self.tex.write(data)


class UIRenderer:
    def __init__(self, gfx):
        self.gfx = gfx
        self.ctx = gfx.ctx
        self.atlas = TextAtlas(self.ctx)
        # Layout is authored in a fixed 1280x720 virtual space and scaled to
        # the real framebuffer, so maximise / fullscreen never breaks the HUD.
        self.VW, self.VH = 1280.0, 720.0
        self.w, self.h = self.VW, self.VH
        self.k = 1.0
        self.gui_scale = 1.0
        self.font_scale = 1.0
        self._fb = (1280, 720)
        self.off = (0.0, 0.0)
        self.res = (self.VW, self.VH)
        self.scale = 1.0
        self._text_max = 12000
        self._shape_max = 600
        self.text_arr = np.zeros(self._text_max, dtype=[("rect", "f4", 4), ("uv", "f4", 4), ("color", "f4", 4)])
        self.shape_arr = np.zeros(self._shape_max, dtype=[("rect", "f4", 4), ("color", "f4", 4), ("rad", "f4", 2), ("rot", "f4", 1)])
        self.text_n = 0
        self.shape_n = 0
        self.text_vao = None
        self.shape_vao = None
        self._text_ibo = None
        self._shape_ibo = None

    def set_gui_scale(self, scale):
        self.gui_scale = max(0.75, min(3.0, float(scale)))
        self.VW = 1280.0 / self.gui_scale
        self.VH = 720.0 / self.gui_scale
        self.resize(*self._fb)

    def set_font_scale(self, scale):
        self.font_scale = max(0.7, min(1.6, float(scale)))

    def resize(self, fw, fh):
        self._fb = (fw, fh)
        fw, fh = max(1, fw), max(1, fh)
        self.k = max(0.35, min(4.0, min(fw / self.VW, fh / self.VH)))
        vw, vh = fw / self.k, fh / self.k
        self.w, self.h = self.VW, self.VH
        self.off = ((vw - self.VW) * 0.5, (vh - self.VH) * 0.5)
        self.res = (vw, vh)
        self.scale = self.k

    def begin(self):
        self.text_n = 0
        self.shape_n = 0
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.disable(moderngl.CULL_FACE)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA

    # ------------------------------------------------------------------ shapes
    def rect(self, x, y, w, h, color, radius=0.0, rot=0.0):
        if self.shape_n >= self._shape_max:
            return
        if w <= 0 or h <= 0 or color[3] <= 0:
            return
        i = self.shape_n
        a = self.shape_arr
        a["rect"][i] = (x, y, w, h)
        a["color"][i] = color
        a["rad"][i] = (radius, 0)
        a["rot"][i] = rot
        self.shape_n += 1

    def line(self, x1, y1, x2, y2, width, color, radius=None):
        import math
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy)
        if ln < 0.5 or width <= 0:
            return
        ang = math.atan2(dy, dx)
        cx, cy = (x1 + x2) * 0.5, (y1 + y2) * 0.5
        if radius is None:
            radius = width * 0.5
        self.rect(cx - ln * 0.5, cy - width * 0.5, ln, width, color, radius, ang)

    def panel(self, x, y, w, h, color=(0.05, 0.06, 0.09, 0.82), radius=12, border=None, border_color=(1, 1, 1, 0.08)):
        self.rect(x, y, w, h, color, radius)
        if border:
            # simple inner highlight line
            self.rect(x, y, w, 1, border_color, 0)

    # ------------------------------------------------------------------ text
    def measure(self, text, size=16, bold=False):
        px = max(6, int(size * self.font_scale * self.k))
        total = 0.0
        for ch in text:
            if ch == "\n":
                continue
            g = self.atlas.glyph(ch, px, bold)
            total += (g[8] if g else px * 0.5) / self.k
        return total

    def wrap(self, text, max_width, size=16, bold=False):
        px = max(6, int(size * self.font_scale * self.k))
        lines = []
        for para in str(text).split("\n"):
            line = ""
            width = 0.0
            for ch in para:
                g = self.atlas.glyph(ch, px, bold)
                adv = (g[8] if g else px * 0.5) / self.k
                if width + adv > max_width and line:
                    lines.append(line)
                    line = ch
                    width = adv
                else:
                    line += ch
                    width += adv
            lines.append(line)
        return lines

    def text(self, text, x, y, size=16, color=(1, 1, 1, 1), bold=False, shadow=True,
             align="left", max_width=None, line_height=None):
        if not text:
            return 0.0
        _orig = size
        size = size * self.font_scale
        px = max(6, int(size * self.k))
        lh = line_height or (size * 1.38)
        lines = self.wrap(text, max_width, _orig, bold) if max_width else str(text).split("\n")
        widest = 0.0
        for li, line in enumerate(lines):
            if not line:
                continue
            tw = sum(((self.atlas.glyph(ch, px, bold)[8] if self.atlas.glyph(ch, px, bold) else px * 0.5) / self.k)
                     for ch in line)
            widest = max(widest, tw)
            ox = x
            if align == "center":
                ox = x - tw / 2
            elif align == "right":
                ox = x - tw
            pen = ox
            base_y = y + li * lh
            for ch in line:
                g = self.atlas.glyph(ch, px, bold)
                if g is None:
                    pen += px * 0.5
                    continue
                u0, v0, u1, v1, gx, gy, gw, gh, adv = g
                gx, gy, gw, gh, adv = gx / self.k, gy / self.k, gw / self.k, gh / self.k, adv / self.k
                if ch != " ":
                    if shadow:
                        self._glyph(pen + gx + 1.0, base_y + gy + 1.0, gw, gh, u0, v0, u1, v1, (0, 0, 0, color[3] * 0.65))
                    self._glyph(pen + gx, base_y + gy, gw, gh, u0, v0, u1, v1, color)
                pen += adv
        return widest

    def _glyph(self, x, y, w, h, u0, v0, u1, v1, color):
        if self.text_n >= self._text_max:
            return
        i = self.text_n
        a = self.text_arr
        a["rect"][i] = (x, y, w, h)
        a["uv"][i] = (u0, v0, u1, v1)
        a["color"][i] = color
        self.text_n += 1

    # ------------------------------------------------------------------ flush
    def flush(self):
        self.atlas.upload()
        ctx = self.ctx
        res = (float(self.res[0]), float(self.res[1]))
        if self.shape_n:
            if self.shape_vao is None:
                self._shape_ibo = ctx.buffer(reserve=self.shape_arr.nbytes)
                self.shape_vao = ctx.vertex_array(self.gfx.programs["shape"], [
                    (self.gfx.ui_quad, "2f", "in_pos"),
                    (self._shape_ibo, "4f 4f 2f 1f/i", "i_rect", "i_color", "i_rad", "i_rot"),
                ])
            self._shape_ibo.orphan(self.shape_arr.nbytes)
            self._shape_ibo.write(self.shape_arr[: self.shape_n].tobytes())
            prog = self.gfx.programs["shape"]
            prog["u_res"].value = res
            if "u_off" in prog:
                prog["u_off"].value = (float(self.off[0]), float(self.off[1]))
            self.shape_vao.render(moderngl.TRIANGLES, vertices=6, instances=self.shape_n)
        if self.text_n:
            if self.text_vao is None:
                self._text_ibo = ctx.buffer(reserve=self.text_arr.nbytes)
                self.text_vao = ctx.vertex_array(self.gfx.programs["text"], [
                    (self.gfx.ui_quad, "2f", "in_pos"),
                    (self._text_ibo, "4f 4f 4f/i", "i_rect", "i_uv", "i_color"),
                ])
            self._text_ibo.orphan(self.text_arr.nbytes)
            self._text_ibo.write(self.text_arr[: self.text_n].tobytes())
            prog = self.gfx.programs["text"]
            prog["u_res"].value = res
            if "u_off" in prog:
                prog["u_off"].value = (float(self.off[0]), float(self.off[1]))
            self.atlas.tex.use(0)
            prog["u_atlas"].value = 0
            self.text_vao.render(moderngl.TRIANGLES, vertices=6, instances=self.text_n)
        ctx.disable(moderngl.BLEND)
