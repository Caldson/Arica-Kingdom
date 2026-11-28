import pathlib
p = pathlib.Path("src/arica/loot.py")
s = p.read_text(encoding="utf-8")
start = s.index("    # ---------------------------------------------------------------- render")
new = '''    # ---------------------------------------------------------------- render
    def draw(self, cam, player_pos, night=0.0):
        """Bottles are drawn through the character instancing path (robust and cheap)."""
        gfx = self.gfx
        self.n = 0
        if not self.visible:
            return
        arr = self.arr
        for (uid, x, z) in self.visible:
            if self.n + 2 > arr.size:
                break
            wobble = math.sin(x * 2.1 + z * 1.7) * 0.18
            body = tx(x, 0.17, z) @ ry(wobble) @ sc(0.11, 0.26, 0.11)
            cap = tx(x, 0.44, z) @ ry(wobble) @ sc(0.075, 0.05, 0.075)
            arr["model"][self.n] = body.flatten(order="F")
            arr["color"][self.n] = (0.38, 0.72, 0.34, 0.35 + 0.35 * night)
            self.n += 1
            arr["model"][self.n] = cap.flatten(order="F")
            arr["color"][self.n] = (0.92, 0.84, 0.58, 0.10)
            self.n += 1
        if self.vao is None:
            prog = gfx.programs["char"]
            self.vbo = gfx.ctx.buffer(reserve=arr.nbytes)
            self.vao = gfx.ctx.vertex_array(prog, [
                (gfx.geo["cube_center"], "3f 3f", "in_pos", "in_norm"),
                (self.vbo, "16f 4f/i", "i_model", "i_color"),
            ])
        self.vbo.orphan(arr.nbytes)
        self.vbo.write(arr[: self.n].tobytes())
        prog = gfx.programs["char"]
        gfx._common(prog, cam)
        self.vao.render(moderngl.TRIANGLES, vertices=36, instances=self.n)
'''
s = s[:start] + new
# import math helpers + new dtype used by draw
s = s.replace('''from . import world as W
from .config import BOTTLE_CHANCE''','''from . import world as W
from .config import BOTTLE_CHANCE
from .mathx import rotate_y as ry, scale as sc, translate as tx''')
s = s.replace('''BOTTLE_DT = np.dtype([("off", "f4", 3), ("dim", "f4", 3), ("yaw", "f4", 1),
                      ("col", "f4", 3), ("meta", "f4", 4)])''','''BOTTLE_DT = np.dtype([("model", "f4", 16), ("color", "f4", 4)])''')
s = s.replace('''        self.arr = np.zeros(self.max_bottles * 2, dtype=BOTTLE_DT)''','''        self.arr = np.zeros(self.max_bottles * 2, dtype=BOTTLE_DT)''')
p.write_text(s, encoding="utf-8")
print("ok")
