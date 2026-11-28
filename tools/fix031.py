# -*- coding: utf-8 -*-
"""0.3.1: free exit after riding + line 1 red badge (3D signage and HUD)."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
INT = ROOT / "src" / "arica" / "interiors.py"
CITY = ROOT / "src" / "arica" / "city.py"
APP = ROOT / "src" / "arica" / "app.py"

# ---------------- exit without ticket -------------------------------------
src = INT.read_text(encoding="utf-8")
src = src.replace('''        self.add_point(-52.0, 1.6, 2.4, "楼梯 · 回到站厅", "metro_stairs", to="hall")
        self.add_point(0.0, 7.4, 2.4, "出站 · 回到站厅", "metro_stairs", to="hall")''', '''        self.add_point(-52.0, 1.6, 2.4, "楼梯 · 回到站厅", "metro_exit", to="hall")
        self.add_point(0.0, 7.4, 2.4, "出站 · 回到站厅", "metro_exit", to="hall")''')

# ---------------- line 1 badge helper --------------------------------------
badge = '''

LINE1_RED = (0.86, 0.17, 0.13)

def line1_badge(b, x, y, z, size=0.9, depth=0.06):
    """Small red square with a white '1' (metro line 1 mark)."""
    b.box_i(x, y, z, size, size, depth, LINE1_RED, emissive=0.75)
    bar_w = size * 0.17
    b.box_i(x + size * 0.06, y - size * 0.05, z - depth * 0.55, bar_w, size * 0.60, depth * 0.5,
            (1.0, 1.0, 1.0), emissive=0.85)
    b.box_i(x - size * 0.13, y + size * 0.22, z - depth * 0.55, size * 0.26, size * 0.14, depth * 0.5,
            (1.0, 1.0, 1.0), emissive=0.85)
'''
src = src.replace("def build_shop_scene(gfx, shop):", badge + "\n\ndef build_shop_scene(gfx, shop):")

# hall: red line badge on the name strip + map board header
src = src.replace('''        b.box_i(-6.0, 3.5, -d * 0.5 + 0.2, 10.0, 0.8, 0.08, (0.12, 0.30, 0.60), emissive=0.5)''', '''        b.box_i(-6.0, 3.5, -d * 0.5 + 0.2, 10.0, 0.8, 0.08, (0.12, 0.18, 0.24), emissive=0.4)
        line1_badge(b, -10.2, 3.5, -d * 0.5 + 0.13, 0.78, 0.05)
        b.box_i(-4.0, 3.5, -d * 0.5 + 0.14, 5.6, 0.10, 0.03, LINE1_RED, emissive=0.6)''')

# platform: hanging boards become red line-1 signs
src = src.replace('''        for x in (-30, 0, 30):
            b.box_i(x, 3.6, 1.0, 9.0, 1.0, 0.12, (0.12, 0.30, 0.60), emissive=0.55)''', '''        for x in (-30, 0, 30):
            b.box_i(x, 3.6, 1.0, 9.0, 1.0, 0.12, (0.12, 0.18, 0.24), emissive=0.4)
            line1_badge(b, x - 4.0, 3.6, 0.93, 0.78, 0.05)
            b.box_i(x + 0.4, 3.6, 0.94, 6.2, 0.12, 0.03, LINE1_RED, emissive=0.6)''')

INT.write_text(src, encoding="utf-8")

# ---------------- entrance pylons: red line 1 -----------------------------
src = CITY.read_text(encoding="utf-8")
src = src.replace('''    # sign pylon: blue-white metro "M"
    b.box_i(x - 4.4, 0.0, z - 2.2, 0.9, 3.4, 0.3, (0.10, 0.28, 0.55))
    b.box_i(x - 4.4, 3.0, z - 2.2, 0.94, 0.7, 0.34, (0.95, 0.95, 0.95), emissive=0.5)
    b.box_i(x + 4.4, 0.0, z + 2.0, 0.9, 3.4, 0.3, (0.10, 0.28, 0.55))''', '''    # sign pylons: red line-1 mark
    b.box_i(x - 4.4, 0.0, z - 2.2, 0.9, 3.2, 0.3, (0.20, 0.20, 0.22))
    b.box_i(x - 4.4, 3.0, z - 2.2, 1.0, 0.9, 0.36, (0.86, 0.17, 0.13), emissive=0.75)
    b.box_i(x - 4.45, 3.02, z - 2.40, 0.36, 0.16, 0.03, (1.0, 1.0, 1.0), emissive=0.85)
    b.box_i(x - 4.40, 2.72, z - 2.40, 0.18, 0.46, 0.03, (1.0, 1.0, 1.0), emissive=0.85)
    b.box_i(x + 4.4, 0.0, z + 2.0, 0.9, 3.2, 0.3, (0.20, 0.20, 0.22))
    b.box_i(x + 4.4, 3.0, z + 2.0, 1.0, 0.9, 0.36, (0.86, 0.17, 0.13), emissive=0.75)
    b.box_i(x + 4.35, 3.02, z + 1.80, 0.36, 0.16, 0.03, (1.0, 1.0, 1.0), emissive=0.85)
    b.box_i(x + 4.40, 2.72, z + 1.80, 0.18, 0.46, 0.03, (1.0, 1.0, 1.0), emissive=0.85)''')
CITY.write_text(src, encoding="utf-8")

# ---------------- app: metro_exit handler + HUD badge ----------------------
src = APP.read_text(encoding="utf-8")
src = src.replace('''        elif action == "metro_stairs":
            if not self.ticket:''', '''        elif action == "metro_exit":
            self._exit_room()
        elif action == "metro_stairs":
            if not self.ticket:''')

src = src.replace('''    def draw_hud(self, frametime):''', '''    def draw_line1_badge(self, ui, x, y, size=18.0):
        ui.rect(x, y, size, size, (0.86, 0.17, 0.13, 1.0), 3)
        ui.text("1", x + size * 0.5, y + size * 0.06, size * 0.78, (1.0, 1.0, 1.0, 1.0),
                bold=True, align="center", shadow=False)

    def draw_hud(self, frametime):''')

src = src.replace('''            if self.mode == "interior":
                ui.text(self.interior_title, 20, 56, 15, (0.95, 0.92, 0.8, 0.95))''', '''            if self.mode == "interior":
                kiosk = getattr(self.interior, "kind", "")
                if kiosk in ("station", "platform", "train"):
                    self.draw_line1_badge(ui, 20, 52, 20)
                    ui.text(self.interior_title, 48, 56, 15, (0.95, 0.92, 0.8, 0.95))
                else:
                    ui.text(self.interior_title, 20, 56, 15, (0.95, 0.92, 0.8, 0.95))''')

APP.write_text(src, encoding="utf-8")
print("0.3.1 exit + line1 badge done")
