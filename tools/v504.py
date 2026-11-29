import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace("            if detail and half < 500.0:", "            if True:")
s=s.replace('''                _named = ("shop", "recycle", "vehicle", "vehicle_charge", "metro_entrance",
                          "plaza", "school", "university", "bus_stop")
                _labels = []
                for poi in W.POIS:
                    if poi.kind not in _named:
                        continue''','''                _labels = []
                for poi in W.POIS:''')
s=s.replace("                for sx0, sy0, nm in _labels[:120]:", "                for sx0, sy0, nm in _labels[:180]:")
# legend background + bottom-safe position
s=s.replace('''        lx, ly = w - 300, max(360, h - 220)
        ui.text("图例", lx, ly, 12, (0.8, 0.88, 1.0, 1.0), bold=True, shadow=False)''','''        lx, ly = w - 300, max(300, h - 240)
        ui.panel(lx - 10, ly - 10, 260, 190, (0.02, 0.03, 0.05, 0.92), 8)
        ui.text("图例", lx, ly, 12, (0.8, 0.88, 1.0, 1.0), bold=True, shadow=False)''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "5.0.3v"','GAME_VERSION = "5.0.4v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("5.0.3.0","5.0.4.0").replace("5.0.3v","5.0.4v").replace("5, 0, 3, 0","5, 0, 4, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("5.0.3v","5.0.4v").replace("5.0.3","5.0.4"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="5.0.4v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("5.0.4 patched")
