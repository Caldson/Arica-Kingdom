import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        elif action == "district_recycle":
            self.start_recycle()''','''        elif action == "district_recycle":
            self.player.money += 0.5
            self.money = self.player.money
            self.toast = "废品回收点：售出空瓶 +$0.50"
            self.toast_timer = 2.2''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "7.1.0v"','GAME_VERSION = "7.2.0v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("7.1.0.0","7.2.0.0").replace("7.1.0v","7.2.0v").replace("7, 1, 0, 0","7, 2, 0, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("7.1.0v","7.2.0v").replace("7.1.0","7.2.0"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="7.2.0v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("7.2.0v")
