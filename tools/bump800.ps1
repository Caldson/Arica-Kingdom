import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            print("SAVE written", path, data["money"], data["pos"])
            return True''','''            print("SAVE written", path, data["money"], data["pos"])
            self._cloud_push()
            return True''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "7.9.0v"','GAME_VERSION = "8.0.0v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("7.9.0.0","8.0.0.0").replace("7.9.0v","8.0.0v").replace("7, 9, 0, 0","8, 0, 0, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("7.9.0v","8.0.0v").replace("7.9.0","8.0.0"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="8.0.0v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("8.0.0v")
