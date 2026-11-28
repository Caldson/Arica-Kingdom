import pathlib
p = pathlib.Path("src/arica/actors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.current_dist += (allowed - self.current_dist) * min(1.0, dt * 10.0)''','''        if allowed < self.current_dist:
            self.current_dist = allowed
        else:
            self.current_dist += (allowed - self.current_dist) * min(1.0, dt * 6.0)''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.spawn = (0.0, 0.0, 4.0)
        self.add_point(-52.0, 1.6, 2.4, "楼梯 · 回到站厅", "metro_stairs", to="hall")''','''        self.spawn = (0.0, 0.0, 4.0)
        self.spawn_yaw = math.pi * 0.5
        self.add_point(-52.0, 1.6, 2.4, "楼梯 · 回到站厅", "metro_stairs", to="hall")''')
s = s.replace('''        self.spawn = (0.0, 0.0, 5.6)
        self.add_exit(0.0, d * 0.5 - 1.2, "回到街道")''','''        self.spawn = (0.0, 0.0, 5.6)
        self.spawn_yaw = math.pi
        self.add_exit(0.0, d * 0.5 - 1.2, "回到街道")''')
s = s.replace('''        self.spawn = (-w * 0.28, 0.0, d * 0.34)''','''        self.spawn = (-w * 0.28, 0.0, d * 0.34)
        self.spawn_yaw = math.pi''')
p.write_text(s, encoding="utf-8")
print("ok")
