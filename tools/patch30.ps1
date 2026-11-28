import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
# restore sidewalks
s = s.replace('''    def _road_sidewalk(self, b, a, e, coord, width, horizontal):
        return
        half = width * 0.5''','''    def _road_sidewalk(self, b, a, e, coord, width, horizontal):
        half = width * 0.5''')
# colliders in Builder
s = s.replace('''    def __init__(self):
        self.city = []''','''    def __init__(self):
        self.colliders = []
        self.city = []''')
s = s.replace('''    def building(self, x, z, w, h, d, yaw=0.0, color=(0.8, 0.8, 0.8), lit=0.5, seed=0.0, style=0.0):
        self.city.append((x, 0.0, z, w, h, d, yaw, *color, seed, lit, style, 0.0))''','''    def building(self, x, z, w, h, d, yaw=0.0, color=(0.8, 0.8, 0.8), lit=0.5, seed=0.0, style=0.0):
        self.city.append((x, 0.0, z, w, h, d, yaw, *color, seed, lit, style, 0.0))
        if h > 2.2 and w > 0.8 and d > 0.8:
            self.colliders.append((x, z, w, d, h))''')
s = s.replace('''    def box_i(self, x, y, z, w, h, d, color, yaw=0.0, emissive=0.0, rough=0.0):
        self.box.append((x, y, z, w, h, d, yaw, *color, emissive, rough, 0.0, 0.0))''','''    def box_i(self, x, y, z, w, h, d, color, yaw=0.0, emissive=0.0, rough=0.0):
        self.box.append((x, y, z, w, h, d, yaw, *color, emissive, rough, 0.0, 0.0))
        if h >= 2.0 and w >= 1.0 and d >= 1.0:
            self.colliders.append((x, z, w, d, y + h))''')
# denser lots
s = s.replace('''        nx = 1 if block.w < 24 else (2 if block.w < 42 else 3)
        nz = 1 if block.d < 24 else (2 if block.d < 42 else 3)''','''        nx = max(1, min(4, int(round(block.w / 16.0))))
        nz = max(1, min(4, int(round(block.d / 16.0))))''')
s = s.replace('''                if rng.random() < 0.12:
                    continue''','''                if rng.random() < 0.07:
                    continue''')
# chunk stores colliders
s = s.replace('''        arrays = self.chunk_arrays(cx, cz)
        chunk.arrays = arrays''','''        arrays, colliders = self.chunk_arrays(cx, cz)
        chunk.arrays = arrays
        chunk.colliders = colliders''')
s = s.replace('''        self._scatter(b, cx, cz, x0, x1, z0, z1)
        return b.arrays()''','''        self._scatter(b, cx, cz, x0, x1, z0, z1)
        return b.arrays(), b.colliders''')
# chunk arrays return tuple; landmarks store colliders
s = s.replace('''            arrays = b.arrays()
            cx, cz = W.W(poi.x), W.W(poi.z)''','''            arrays = b.arrays()
            colliders = b.colliders
            cx, cz = W.W(poi.x), W.W(poi.z)''')
s = s.replace('''                "arrays": arrays, "vaos": None, "built": False,''','''                "arrays": arrays, "colliders": colliders, "vaos": None, "built": False,''')
# Chunk slots
s = s.replace('''    __slots__ = ("cx", "cz", "vaos", "ibos", "shadow_vaos", "arrays", "center", "radius", "built", "visible")''','''    __slots__ = ("cx", "cz", "vaos", "ibos", "shadow_vaos", "arrays", "colliders", "center", "radius", "built", "visible")''')
s = s.replace('''        self.shadow_vaos = {}
        self.arrays = {}''','''        self.shadow_vaos = {}
        self.arrays = {}
        self.colliders = []''')
p.write_text(s, encoding="utf-8")

# ---------- road shader: orientation-aware markings
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''out vec3 v_world;
out vec3 v_local;
out vec4 v_info;
uniform mat4 u_vp;
void main() {''','''out vec3 v_world;
out vec3 v_local;
out vec3 v_dim;
out vec4 v_info;
uniform mat4 u_vp;
void main() {''')
s = s.replace('''    v_world = wp;
    v_local = lp;
    v_info = i_info;
    gl_Position = u_vp * vec4(wp, 1.0);''','''    v_world = wp;
    v_local = lp;
    v_dim = i_dim;
    v_info = i_info;
    gl_Position = u_vp * vec4(wp, 1.0);''')
s = s.replace('''in vec3 v_world;
in vec3 v_local;
in vec4 v_info;
out vec4 f_color;

void main() {
    float lanes = max(v_info.x, 1.0);''','''in vec3 v_world;
in vec3 v_local;
in vec3 v_dim;
in vec4 v_info;
out vec4 f_color;

void main() {
    float lanes = max(v_info.x, 1.0);
    float across = (v_dim.x > v_dim.z) ? v_local.z : v_local.x;
    float along = (v_dim.x > v_dim.z) ? v_local.x : v_local.z;''')
s = s.replace('''        float u = abs(v_local.x) * 2.0;
        float dash = step(0.45, fract(v_local.z / 9.0));''','''        float u = abs(across) * 2.0;
        float dash = step(0.45, fract(along / 9.0));''')
s = s.replace('''    if (kind > 1.5) {
        col = vec3(0.70, 0.72, 0.75);
        if (fract(v_local.z / 0.9) < 0.55) col = vec3(0.90, 0.91, 0.92);
    } else if (kind > 0.5) {
        col = vec3(0.35, 0.35, 0.37);''','''    if (kind > 1.5) {
        col = vec3(0.62, 0.64, 0.66);
        if (fract(along / 0.9) < 0.55) col = vec3(0.72, 0.73, 0.74);
    } else if (kind > 0.5) {
        col = vec3(0.40, 0.40, 0.42);''')
p.write_text(s, encoding="utf-8")
print("ok")
