import pathlib
# ---- text.py: rotation-capable shape lines
p = pathlib.Path("src/arica/text.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.shape_arr = np.zeros(self._shape_max, dtype=[("rect", "f4", 4), ("color", "f4", 4), ("rad", "f4", 2)])''','''        self.shape_arr = np.zeros(self._shape_max, dtype=[("rect", "f4", 4), ("color", "f4", 4), ("rad", "f4", 2), ("rot", "f4", 1)])''')
s = s.replace('''    def rect(self, x, y, w, h, color, radius=0.0):
        if self.shape_n >= self._shape_max:
            return
        if w <= 0 or h <= 0 or color[3] <= 0:
            return
        i = self.shape_n
        a = self.shape_arr
        a["rect"][i] = (x, y, w, h)
        a["color"][i] = color
        a["rad"][i] = (radius, 0)
        self.shape_n += 1''','''    def rect(self, x, y, w, h, color, radius=0.0, rot=0.0):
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
        self.rect(cx - ln * 0.5, cy - width * 0.5, ln, width, color, radius, ang)''')
s = s.replace('''                    (self._shape_ibo, "4f 4f 2f/i", "i_rect", "i_color", "i_rad"),''','''                    (self._shape_ibo, "4f 4f 2f 1f/i", "i_rect", "i_color", "i_rad", "i_rot"),''')
p.write_text(s, encoding="utf-8")

# ---- gfx shader: rotate shape quads
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''in vec2 i_rad;
out vec2 v_uv;
out vec4 v_color;
out vec2 v_rad;
out vec2 v_size;
uniform vec2 u_res;
uniform vec2 u_off;
void main() {
    vec2 p = in_pos * 0.5 + 0.5;
    v_uv = p;
    v_color = i_color;
    v_rad = i_rad;
    v_size = i_rect.zw;
    vec2 screen = i_rect.xy + u_off + p * i_rect.zw;''','''in vec2 i_rad;
in float i_rot;
out vec2 v_uv;
out vec4 v_color;
out vec2 v_rad;
out vec2 v_size;
uniform vec2 u_res;
uniform vec2 u_off;
void main() {
    vec2 p = in_pos * 0.5 + 0.5;
    v_uv = p;
    v_color = i_color;
    v_rad = i_rad;
    v_size = i_rect.zw;
    vec2 local = p * i_rect.zw - i_rect.zw * 0.5;
    float ca = cos(i_rot), sa = sin(i_rot);
    local = vec2(local.x * ca - local.y * sa, local.x * sa + local.y * ca);
    vec2 screen = i_rect.xy + i_rect.zw * 0.5 + local + u_off;''')
p.write_text(s, encoding="utf-8")
print("ok")
