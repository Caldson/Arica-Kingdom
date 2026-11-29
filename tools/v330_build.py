import pathlib, random
p=pathlib.Path("src/arica/city.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        for item in self.buildings.get((cx, cz), ()):
            b.city.append(item)
            wx, wz, wm, h, dm = item[0], item[2], item[3], item[4], item[5]
            b.colliders.append((wx, wz, wm, dm, h))''','''        for item in self.buildings.get((cx, cz), ()):
            b.city.append(item)
            wx, wz, wm, h, dm = item[0], item[2], item[3], item[4], item[5]
            b.colliders.append((wx, wz, wm, dm, h))
            # 3.3.0 building detail: parapet, water tank, AC units, roof edge
            if h > 8:
                pr = 0.55
                pc = (0.62, 0.60, 0.56)
                b.box_i(wx, h, wz + dm * 0.5 - 0.3, wm, 0.9, 0.6, pc)
                b.box_i(wx, h, wz - dm * 0.5 + 0.3, wm, 0.9, 0.6, pc)
                b.box_i(wx + wm * 0.5 - 0.3, h, wz, 0.6, 0.9, dm, pc)
                b.box_i(wx - wm * 0.5 + 0.3, h, wz, 0.6, 0.9, dm, pc)
                rng = random.Random(int(item[11] * 1000) & 0xFFFF)
                if rng.random() < 0.55:
                    b.cyl_i(wx + rng.uniform(-wm * 0.2, wm * 0.2), h + 1.6,
                            wz + rng.uniform(-dm * 0.2, dm * 0.2),
                            2.2, 3.2, 2.2, (0.72, 0.72, 0.74))
                for _k in range(2):
                    b.box_i(wx + rng.uniform(-wm * 0.3, wm * 0.3), h + 0.55,
                            wz + rng.uniform(-dm * 0.3, dm * 0.3),
                            1.6, 1.1, 1.4, (0.55, 0.57, 0.60))''')
p.write_text(s,encoding="utf-8")
print("building detail patch")
