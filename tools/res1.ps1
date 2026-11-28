import pathlib
p = pathlib.Path("src/arica/text.py")
s = p.read_text(encoding="utf-8")

s = s.replace('''        self.w = max(1, gfx.width)
        self.h = max(1, gfx.height)
        self.scale = 1.0''','''        # Layout is authored in a fixed 1280x720 virtual space and scaled to
        # the real framebuffer, so maximise / fullscreen never breaks the HUD.
        self.VW, self.VH = 1280.0, 720.0
        self.w, self.h = self.VW, self.VH
        self.k = 1.0
        self.off = (0.0, 0.0)
        self.res = (self.VW, self.VH)
        self.scale = 1.0''')

s = s.replace('''    def resize(self, w, h):
        self.w, self.h = max(1, w), max(1, h)
        self.scale = max(0.7, min(1.6, h / 720.0))''','''    def resize(self, fw, fh):
        fw, fh = max(1, fw), max(1, fh)
        self.k = max(0.35, min(4.0, fh / self.VH))
        vw, vh = fw / self.k, fh / self.k
        self.w, self.h = self.VW, self.VH
        self.off = ((vw - self.VW) * 0.5, (vh - self.VH) * 0.5)
        self.res = (vw, vh)
        self.scale = self.k''')

s = s.replace('''    def measure(self, text, size=16, bold=False):
        px = max(6, int(size * self.scale))
        total = 0.0
        for ch in text:
            if ch == "\\n":
                continue
            g = self.atlas.glyph(ch, px, bold)
            total += g[8] if g else px * 0.5
        return total''','''    def measure(self, text, size=16, bold=False):
        px = max(6, int(size * self.k))
        total = 0.0
        for ch in text:
            if ch == "\\n":
                continue
            g = self.atlas.glyph(ch, px, bold)
            total += (g[8] if g else px * 0.5) / self.k
        return total''')

s = s.replace('''    def wrap(self, text, max_width, size=16, bold=False):
        px = max(6, int(size * self.scale))
        lines = []
        for para in str(text).split("\\n"):
            line = ""
            width = 0.0
            for ch in para:
                g = self.atlas.glyph(ch, px, bold)
                adv = g[8] if g else px * 0.5''','''    def wrap(self, text, max_width, size=16, bold=False):
        px = max(6, int(size * self.k))
        lines = []
        for para in str(text).split("\\n"):
            line = ""
            width = 0.0
            for ch in para:
                g = self.atlas.glyph(ch, px, bold)
                adv = (g[8] if g else px * 0.5) / self.k''')

s = s.replace('''        px = max(6, int(size * self.scale))
        lh = line_height or (px * 1.38)
        lines = self.wrap(text, max_width, size, bold) if max_width else str(text).split("\\n")
        widest = 0.0
        for li, line in enumerate(lines):
            if not line:
                continue
            tw = sum((self.atlas.glyph(ch, px, bold)[8] if self.atlas.glyph(ch, px, bold) else px * 0.5) for ch in line)''','''        px = max(6, int(size * self.k))
        lh = line_height or (size * 1.38)
        lines = self.wrap(text, max_width, size, bold) if max_width else str(text).split("\\n")
        widest = 0.0
        for li, line in enumerate(lines):
            if not line:
                continue
            tw = sum(((self.atlas.glyph(ch, px, bold)[8] if self.atlas.glyph(ch, px, bold) else px * 0.5) / self.k)
                     for ch in line)''')

s = s.replace('''                u0, v0, u1, v1, gx, gy, gw, gh, adv = g
                if ch != " ":
                    if shadow:
                        self._glyph(pen + gx + 1.2, base_y + gy + 1.2, gw, gh, u0, v0, u1, v1, (0, 0, 0, color[3] * 0.65))
                    self._glyph(pen + gx, base_y + gy, gw, gh, u0, v0, u1, v1, color)
                pen += adv''','''                u0, v0, u1, v1, gx, gy, gw, gh, adv = g
                gx, gy, gw, gh, adv = gx / self.k, gy / self.k, gw / self.k, gh / self.k, adv / self.k
                if ch != " ":
                    if shadow:
                        self._glyph(pen + gx + 1.0, base_y + gy + 1.0, gw, gh, u0, v0, u1, v1, (0, 0, 0, color[3] * 0.65))
                    self._glyph(pen + gx, base_y + gy, gw, gh, u0, v0, u1, v1, color)
                pen += adv''')

s = s.replace('''    def flush(self):
        self.atlas.upload()
        ctx = self.ctx
        res = (float(self.w), float(self.h))''','''    def flush(self):
        self.atlas.upload()
        ctx = self.ctx
        res = (float(self.res[0]), float(self.res[1]))''')
s = s.replace('''            prog = self.gfx.programs["shape"]
            prog["u_res"].value = res''','''            prog = self.gfx.programs["shape"]
            prog["u_res"].value = res
            if "u_off" in prog:
                prog["u_off"].value = (float(self.off[0]), float(self.off[1]))''')
s = s.replace('''            prog = self.gfx.programs["text"]
            prog["u_res"].value = res''','''            prog = self.gfx.programs["text"]
            prog["u_res"].value = res
            if "u_off" in prog:
                prog["u_off"].value = (float(self.off[0]), float(self.off[1]))''')
p.write_text(s, encoding="utf-8")

# shaders: offset uniform
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''out vec2 v_rad;
out vec2 v_size;
uniform vec2 u_res;
void main() {
    vec2 p = in_pos * 0.5 + 0.5;
    v_uv = p;
    v_color = i_color;
    v_rad = i_rad;
    v_size = i_rect.zw;
    vec2 screen = i_rect.xy + p * i_rect.zw;''','''out vec2 v_rad;
out vec2 v_size;
uniform vec2 u_res;
uniform vec2 u_off;
void main() {
    vec2 p = in_pos * 0.5 + 0.5;
    v_uv = p;
    v_color = i_color;
    v_rad = i_rad;
    v_size = i_rect.zw;
    vec2 screen = i_rect.xy + u_off + p * i_rect.zw;''')
s = s.replace('''out vec2 v_uv;
out vec4 v_color;
uniform vec2 u_res;
void main() {
    v_uv = mix(i_uv.xy, i_uv.zw, in_pos * 0.5 + 0.5);
    v_color = i_color;
    vec2 screen = i_rect.xy + (in_pos * 0.5 + 0.5) * i_rect.zw;''','''out vec2 v_uv;
out vec4 v_color;
uniform vec2 u_res;
uniform vec2 u_off;
void main() {
    v_uv = mix(i_uv.xy, i_uv.zw, in_pos * 0.5 + 0.5);
    v_color = i_color;
    vec2 screen = i_rect.xy + u_off + (in_pos * 0.5 + 0.5) * i_rect.zw;''')
p.write_text(s, encoding="utf-8")
print("ok")
