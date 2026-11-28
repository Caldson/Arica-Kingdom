import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
anchor = "    def update_play(self, dt):"
method = '''    def update_fly(self, dt):
        K = self.wnd.keys
        speed = 26.0 * (4.0 if K.LEFT_SHIFT in self.keys else 1.0)
        fwd = np.array([math.sin(self.yaw) * math.cos(self.pitch), math.sin(self.pitch),
                        math.cos(self.yaw) * math.cos(self.pitch)], F32)
        right = normalize(np.cross(fwd, np.array([0, 1, 0], F32)))
        move = np.zeros(3, F32)
        if K.W in self.keys:
            move += fwd
        if K.S in self.keys:
            move -= fwd
        if K.D in self.keys:
            move += right
        if K.A in self.keys:
            move -= right
        if K.SPACE in self.keys:
            move[1] += 1
        if K.LEFT_CTRL in self.keys:
            move[1] -= 1
        if np.linalg.norm(move) > 0:
            self.fly_pos += normalize(move) * speed * dt

'''
assert "def update_fly" not in s
s = s.replace(anchor, method + anchor)
p.write_text(s, encoding="utf-8")
print("added update_fly")
