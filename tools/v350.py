import pathlib
p=pathlib.Path("src/arica/city.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            # 3.3.0 building detail: parapet, water tank, AC units, roof edge''','''            # 3.5.0 building remodel: podium, body, crown, corner columns, balconies
            _r, _g, _b = item[7], item[8], item[9]
            _seed, _style, _lit = item[11], item[12], item[10]

            def _row(px, py, pz, pw, ph, pd, cr, cg, cb, sd=None):
                b.city.append((px, py, pz, pw, ph, pd, 0.0, cr, cg, cb,
                               _lit, _seed if sd is None else sd, _style, 0.0))

            _row(wx, 0.0, wz, wm, 3.0, dm, _r * 0.72, _g * 0.72, _b * 0.72)
            _row(wx, 0.0, wz - dm * 0.5 + 0.16, wm * 0.86, 2.6, 0.3,
                 min(1.0, _r + 0.12), min(1.0, _g + 0.12), min(1.0, _b + 0.12))
            for _sx in (-0.5, 0.5):
                for _sz in (-0.5, 0.5):
                    _row(wx + _sx * (wm - 0.9), h * 0.45, wz + _sz * (dm - 0.9),
                         0.9, h * 0.9, 0.9, min(1.0, _r + 0.06), min(1.0, _g + 0.06), min(1.0, _b + 0.06))
            for _by in (6.0, 10.5, 15.0):
                if h > _by + 3.0:
                    _row(wx, _by, wz - dm * 0.5 + 0.2, wm * 0.8, 0.45, 0.4,
                         _r * 0.85, _g * 0.85, _b * 0.85)
            if h > 18.0:
                _row(wx, h, wz, wm * 0.74, 2.6, dm * 0.74,
                     min(1.0, _r + 0.08), min(1.0, _g + 0.08), min(1.0, _b + 0.08))
            if h > 40.0:
                _row(wx, h + 2.6, wz, 1.2, 7.0, 1.2, 0.72, 0.72, 0.74)
                _row(wx, h + 9.6, wz, 0.5, 2.0, 0.5, 1.0, 0.35, 0.25)
            # 3.3.0 building detail: parapet, water tank, AC units, roof edge''')
p.write_text(s,encoding="utf-8")
print("building remodel")
