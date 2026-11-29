import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
bad='''        ui.begin()
        if self.search_active:
            if key == K.ESCAPE:
                self.search_active = False
            elif key == K.BACKSPACE:
                self.search_text = self.search_text[:-1]
                self._search_update()
            elif key == K.ENTER:
                self._search_choose()
            return
        if self.search_active:'''
good='''        ui.begin()
        if self.search_active:'''
if bad not in s: raise SystemExit("pattern missing")
s=s.replace(bad,good)
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "4.1.8v"','GAME_VERSION = "4.1.9v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("4.1.8.0","4.1.9.0").replace("4.1.8v","4.1.9v").replace("4, 1, 8, 0","4, 1, 9, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("4.1.8v","4.1.9v").replace("4.1.8","4.1.9"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="4.1.9v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("4.1.9 patched")
