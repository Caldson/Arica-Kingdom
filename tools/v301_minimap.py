import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
add = '''        # metro tracks of every line
        for _ln, _info in W.ALL_LINES.items():
            _track = _info.get("track") or []
            for _i in range(len(_track) - 1):
                x1, z1 = W.W(_track[_i][0]), W.W(_track[_i][1])
                x2, z2 = W.W(_track[_i + 1][0]), W.W(_track[_i + 1][1])
                if abs(z1 - pz) > radius_m * 2 and abs(z2 - pz) > radius_m * 2:
                    continue
                ui.line(cx + (x1 - px) * scale, cy - (z1 - pz) * scale,
                        cx + (x2 - px) * scale, cy - (z2 - pz) * scale, 1.5, (0.35, 0.62, 1.0, 0.5))

        # names of nearby places
        _near = []
        for _poi in W.POIS:
            _wx, _wz = W.W(_poi.x), W.W(_poi.z)
            _d = math.hypot(_wx - px, _wz - pz)
            if _d < radius_m:
                _near.append((_d, _poi))
        _near.sort(key=lambda t: t[0])
        for _d, _poi in _near[:22]:
            _sx = cx + (W.W(_poi.x) - px) * scale
            _sy = cy - (W.W(_poi.z) - pz) * scale
            if mx + 4 < _sx < mx + size - 4 and my + 4 < _sy < my + size - 4:
                ui.text(_poi.name, _sx + 3, _sy - 4, 7, (0.85, 0.9, 1.0, 0.8), shadow=False)

        # player arrow (dot + heading tick)'''
s = s.replace("        # player arrow (dot + heading tick)", add, 1)
p.write_text(s,encoding="utf-8")
print("minimap add")
