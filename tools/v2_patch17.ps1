import pathlib
# ---- loot cleanup + bigger bottles
p = pathlib.Path("src/arica/loot.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.visible = vis
        if getattr(self, "test_spawn", False):
            import math as _m
            fx = player_pos[0] + _m.sin(0.0) * 0
            self.visible.append(("TEST", player_pos[0] + 0.0, player_pos[2] + 6.0))''','''        self.visible = vis''')
s = s.replace('''        if not getattr(self, "_logged", False):
            self._logged = True
            print("BOTTLEDRAW", self.n, "first", self.visible[0])
''','''''')
s = s.replace('''            body = tx(x, 0.17, z) @ ry(wobble) @ sc(0.11, 0.26, 0.11)
            cap = tx(x, 0.44, z) @ ry(wobble) @ sc(0.075, 0.05, 0.075)
            arr["model"][self.n] = body.flatten(order="F")
            arr["color"][self.n] = (0.38, 0.72, 0.34, 0.35 + 0.35 * night)
            self.n += 1
            arr["model"][self.n] = cap.flatten(order="F")
            arr["color"][self.n] = (0.92, 0.84, 0.58, 0.10)''','''            body = tx(x, 0.20, z) @ ry(wobble) @ sc(0.17, 0.40, 0.17)
            cap = tx(x, 0.60, z) @ ry(wobble) @ sc(0.10, 0.06, 0.10)
            arr["model"][self.n] = body.flatten(order="F")
            arr["color"][self.n] = (0.42, 0.85, 0.38, 0.55 + 0.9 * night)
            self.n += 1
            arr["model"][self.n] = cap.flatten(order="F")
            arr["color"][self.n] = (0.95, 0.88, 0.62, 0.25)''')
p.write_text(s, encoding="utf-8")
# ---- app remove debug prints and test flag
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.bottles = BottleField(self.gfx)
        self.bottles.test_spawn = bool(CLI.get("bottle_test"))''','''        self.bottles = BottleField(self.gfx)''')
start = s.find('        if self.frames == 30 and CLI["shot"]:')
if start != -1:
    end = s.find('        self._cap_fps', start)
    s = s[:start] + s[end:]
start = s.find('                if self.frames == 32 and CLI["shot"]:')
if start != -1:
    end = s.find('                if self.preset == "high":', start)
    s = s[:start] + s[end:]
p.write_text(s, encoding="utf-8")
print("ok")
