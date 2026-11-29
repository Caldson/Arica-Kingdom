import pathlib, json
p=pathlib.Path("src/arica/text.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        size = size * self.font_scale
        px = max(6, int(size * self.k))
        lh = line_height or (size * 1.38)
        lines = self.wrap(text, max_width, size, bold) if max_width else str(text).split("\\n")''','''        _orig = size
        size = size * self.font_scale
        px = max(6, int(size * self.k))
        lh = line_height or (size * 1.38)
        lines = self.wrap(text, max_width, _orig, bold) if max_width else str(text).split("\\n")''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "7.2.0v"','GAME_VERSION = "7.3.0v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("7.2.0.0","7.3.0.0").replace("7.2.0v","7.3.0v").replace("7, 2, 0, 0","7, 3, 0, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("7.2.0v","7.3.0v").replace("7.2.0","7.3.0"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="7.3.0v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("7.3.0v")
