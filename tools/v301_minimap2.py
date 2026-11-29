import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            _track = _info.get("track") or []
            for _i in range(len(_track) - 1):
                x1, z1 = W.W(_track[_i][0]), W.W(_track[_i][1])
                x2, z2 = W.W(_track[_i + 1][0]), W.W(_track[_i + 1][1])''','''            _raw = _info.get("track") or []
            if _raw and not isinstance(_raw[0], (list, tuple)):
                _track = [(_raw[_i], _raw[_i + 1]) for _i in range(0, len(_raw) - 1, 2)]
            else:
                _track = _raw
            for _i in range(len(_track) - 1):
                x1, z1 = W.W(_track[_i][0]), W.W(_track[_i][1])
                x2, z2 = W.W(_track[_i + 1][0]), W.W(_track[_i + 1][1])''')
p.write_text(s,encoding="utf-8")
print("ok")
