import pathlib
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        def arr(rows, dt):
            if not rows:
                return np.zeros(0, dtype=dt)
            return np.array(rows, dtype=dt)''','''        def arr(rows, dt):
            if not rows:
                return np.zeros(0, dtype=dt)
            n = len(rows)
            out = np.zeros(n, dtype=dt)
            flat = np.array(rows, dtype="f4")
            out.view("f4").reshape(n, dt.itemsize // 4)[:] = flat
            return out''')
p.write_text(s, encoding="utf-8")
print("ok")
