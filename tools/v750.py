import pathlib, json
p=pathlib.Path("src/arica/actors.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    r = player.radius
    feet = player.pos[1]''','''    r = player.radius
    _veh = getattr(player, "vehicle_speed", 0.0) > 0.0
    if _veh:
        r = 0.26
    feet = player.pos[1]''')
s=s.replace('''    for (cx, cz, cw, cd, ch) in colliders:
        if feet + 0.45 >= ch:''','''    for (cx, cz, cw, cd, ch) in colliders:
        if _veh and cw < 1.8 and cd < 1.8:
            continue
        if feet + 0.45 >= ch:''')
s=s.replace('''    for (cx, cz, cw, cd, ch) in colliders:
        if feet + 0.45 >= ch:
            continue
        if head <= 0.0:''','''    for (cx, cz, cw, cd, ch) in colliders:
        if _veh and cw < 1.8 and cd < 1.8:
            continue
        if feet + 0.45 >= ch:
            continue
        if head <= 0.0:''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "7.4.0v"','GAME_VERSION = "7.5.0v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("7.4.0.0","7.5.0.0").replace("7.4.0v","7.5.0v").replace("7, 4, 0, 0","7, 5, 0, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("7.4.0v","7.5.0v").replace("7.4.0","7.5.0"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="7.5.0v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("7.5.0v")
