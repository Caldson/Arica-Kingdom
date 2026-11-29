import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            _pp = getattr(self.interior, "points", []) or []''','''            _pp = getattr(self.interior, "interactions", []) or []''')
s=s.replace('''            for _pt in _pp:
                _dd = math.hypot(_pt.x - p.pos[0], _pt.z - p.pos[2])
                _near.append((_dd, _pt))''','''            for _pt in _pp:
                _px, _pz = _pt.get("x", 0.0), _pt.get("z", 0.0)
                _dd = math.hypot(_px - p.pos[0], _pz - p.pos[2])
                _near.append((_dd, _pt))''')
s=s.replace('''            for _dd, _pt in _near[:14]:
                _sx = mx + size / 2 + (_pt.x - p.pos[0]) * _ps
                _sy = my + size / 2 - (_pt.z - p.pos[2]) * _ps''','''            for _dd, _pt in _near[:14]:
                _sx = mx + size / 2 + (_pt.get("x", 0.0) - p.pos[0]) * _ps
                _sy = my + size / 2 - (_pt.get("z", 0.0) - p.pos[2]) * _ps''')
s=s.replace('''                    ui.text(_pt.label[:10], _sx + 3, _sy - 3, 7''','''                    ui.text(str(_pt.get("label", ""))[:10], _sx + 3, _sy - 3, 7''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "7.5.0v"','GAME_VERSION = "7.6.0v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("7.5.0.0","7.6.0.0").replace("7.5.0v","7.6.0v").replace("7, 5, 0, 0","7, 6, 0, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("7.5.0v","7.6.0v").replace("7.5.0","7.6.0"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="7.6.0v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("7.6.0v")
