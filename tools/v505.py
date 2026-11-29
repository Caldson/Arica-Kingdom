import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        for i, (col, label) in enumerate(legend):
            yy = ly + 20 + i * 19
            ui.rect(lx, yy + 2, 9, 9, (*col, 1.0), 2)
            ui.text(label, lx + 16, yy - 1, 11, (0.78, 0.85, 0.95, 0.95), shadow=False)''','''        for i, (col, label) in enumerate(legend):
            yy = ly + 20 + i * 19
            ui.rect(lx, yy - 1, 14, 14, (1.0, 1.0, 1.0, 0.85), 0)
            ui.rect(lx + 1, yy, 12, 12, (*col, 1.0), 0)
            ui.text(label, lx + 22, yy - 3, 11, (0.82, 0.88, 0.98, 1.0), shadow=False)''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "5.0.4v"','GAME_VERSION = "5.0.5v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("5.0.4.0","5.0.5.0").replace("5.0.4v","5.0.5v").replace("5, 0, 4, 0","5, 0, 5, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("5.0.4v","5.0.5v").replace("5.0.4","5.0.5"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="5.0.5v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("5.0.5")
