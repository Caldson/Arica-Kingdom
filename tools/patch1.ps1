import re, pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")

# heights in metres
s = s.replace('''                if district == "downtown":
                    h = rng.uniform(14, 34) * (0.6 + dens * 0.7)
                elif district == "midtown":
                    h = rng.uniform(7, 18) * (0.7 + dens * 0.4)
                elif district == "university":
                    h = rng.uniform(8, 16)
                elif district == "suburb":
                    h = rng.uniform(6, 11)
                else:
                    h = rng.uniform(5, 9)''','''                if district == "downtown":
                    h = rng.uniform(22, 62) * (0.55 + dens * 0.55)
                elif district == "midtown":
                    h = rng.uniform(11, 30) * (0.7 + dens * 0.45)
                elif district == "university":
                    h = rng.uniform(10, 22)
                elif district == "suburb":
                    h = rng.uniform(7, 14)
                else:
                    h = rng.uniform(5, 10)''')

s = s.replace('''                key = (math.floor(wx / 64.0), math.floor(wz / 64.0))
                buckets.setdefault(key, []).append(
                    ("b", wx, wz, wm, h * 3.0 * 0.55 + 3.0, dm, 0.0, col, lit, seed, style))''','''                key = (math.floor(wx / 64.0), math.floor(wz / 64.0))
                row = (wx, 0.0, wz, wm, h, dm, 0.0, float(col[0]), float(col[1]), float(col[2]),
                       float(lit), float(seed), float(style), 0.0)
                buckets.setdefault(key, []).append(row)''')

p.write_text(s, encoding="utf-8")
print("patched city heights")
