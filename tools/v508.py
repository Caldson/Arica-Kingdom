import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            ui.line(lx + 2, yy + 5, lx + 16, yy + 5, 12, (*col, 1.0))
            ui.text(label, lx + 22, yy - 3, 11, (0.82, 0.88, 0.98, 1.0), shadow=False)''','''            ui.text("● " + label, lx, yy - 3, 12, (*col, 1.0), shadow=False)''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "5.0.7v"','GAME_VERSION = "5.0.8v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("5.0.7.0","5.0.8.0").replace("5.0.7v","5.0.8v").replace("5, 0, 7, 0","5, 0, 8, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("5.0.7v","5.0.8v").replace("5.0.7","5.0.8"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="5.0.8v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("5.0.8")
