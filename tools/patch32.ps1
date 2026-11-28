import pathlib
p = pathlib.Path("src/arica/actors.py")
s = p.read_text(encoding="utf-8")
start = s.index("    def add_character(")
end = s.index("    def _part(self,")
new = '''    def add_character(self, x, y, z, yaw, phase, moving, skin, shirt, pants, hair, shirt_extra=0.0):
        if self.n + 12 >= self.MAX_PARTS:
            return
        swing = math.sin(phase) * (0.62 if moving else 0.03)
        swing2 = math.sin(phase + math.pi) * (0.62 if moving else 0.03)
        bob = abs(math.sin(phase)) * 0.045 if moving else 0.0
        p = (x, y + bob, z)
        self._part(p, yaw, 0.0, 0.92, 0.0, 0.0, (0.30, 0.18, 0.22), pants)
        self._part(p, yaw, 0.0, 1.20, 0.0, 0.0, (0.42, 0.54, 0.25), shirt, extra=shirt_extra)
        self._part(p, yaw, 0.0, 1.52, 0.0, 0.0, (0.13, 0.12, 0.13), skin)
        self._part(p, yaw, 0.0, 1.64, 0.0, 0.0, (0.235, 0.27, 0.235), skin)
        self._part(p, yaw, 0.0, 1.77, 0.0, 0.0, (0.245, 0.10, 0.235), hair)
        self._part_arm(p, yaw, 0.265, 1.42, swing2, skin, shirt)
        self._part_arm(p, yaw, -0.265, 1.42, swing, skin, shirt)
        self._part_leg(p, yaw, 0.105, 0.92, swing, pants)
        self._part_leg(p, yaw, -0.105, 0.92, swing2, pants)

'''
s = s[:start] + new + s[end:]
# clean _part_arm
start = s.index("    def _part_arm(")
end = s.index("    def _part_leg(")
new_arm = '''    def _part_arm(self, p, yaw, lx, ly, swing, skin, shirt):
        c, s = math.cos(yaw), math.sin(yaw)
        ox = lx * c
        oz = -lx * s
        base = translate(p[0] + ox, p[1] + ly, p[2] + oz) @ rotate_y(yaw)
        cs, ss = math.cos(swing), math.sin(swing)
        rx = np.eye(4, dtype=F32)
        rx[1, 1] = cs
        rx[1, 2] = -ss
        rx[2, 1] = ss
        rx[2, 2] = cs
        m = base @ rx @ translate(0, -0.22, 0) @ scale(0.105, 0.44, 0.105)
        self._push(m, skin)
        m2 = base @ rx @ translate(0, -0.08, 0) @ scale(0.15, 0.22, 0.15)
        self._push(m2, shirt)

'''
s = s[:start] + new_arm + s[end:]
p.write_text(s, encoding="utf-8")
print("ok")
