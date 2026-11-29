import pathlib, json
p=pathlib.Path("src/arica/ui.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    items = []
    for poi in near:
        items.append({"label": poi.name, "sub": "打车前往 · 按距离计价", "action": "taxi_start", "poi": poi})''','''    items = [{"label": "输入目的地（搜索名称）", "sub": "输入店名/站名/小区名后自动前往",
              "action": "taxi_search"}]
    if getattr(app, "taxi_dest", None) is not None:
        items.append({"label": f"前往已选：{app.taxi_dest.name}",
                      "sub": f"坐标 ({app.taxi_dest.x:.0f}, {app.taxi_dest.z:.0f}) · 按距离计价",
                      "action": "taxi_start_selected"})
    for poi in near:
        items.append({"label": poi.name, "sub": "打车前往 · 按距离计价", "action": "taxi_start", "poi": poi})''')
p.write_text(s,encoding="utf-8")

p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    def _search_choose(self):
        if not self.search_results:
            return
        poi = self.search_results[0]
        self.taxi_dest = poi
        self.search_active = False
        self.toast = f"已选：{poi.name}（地图坐标 {poi.x:.0f}, {poi.z:.0f}）"
        self.toast_timer = 3.0''','''    def _search_choose(self):
        if not self.search_results:
            return
        poi = self.search_results[0]
        self.taxi_dest = poi
        self.search_active = False
        if getattr(self, "taxi_search", False):
            self.taxi_search = False
            self._start_taxi(poi)
            return
        self.toast = f"已选：{poi.name}（地图坐标 {poi.x:.0f}, {poi.z:.0f}）"
        self.toast_timer = 3.0''')
s=s.replace('''        elif action == "taxi_start":
            self._start_taxi(item["poi"])''','''        elif action == "taxi_search":
            self.screens.close()
            self.state = "play"
            self.taxi_search = True
            self.search_active = True
            self.search_text = ""
            self.search_results = []
        elif action == "taxi_start_selected":
            if self.taxi_dest is not None:
                self._start_taxi(self.taxi_dest)
        elif action == "taxi_start":
            self._start_taxi(item["poi"])''')
s=s.replace('''        if self.search_active:
            if key == K.ESCAPE:
                self.search_active = False''','''        if self.search_active:
            if key == K.ESCAPE:
                self.search_active = False
                self.taxi_search = False''')
p.write_text(s,encoding="utf-8")

root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "4.1.9v"','GAME_VERSION = "4.1.10v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("4.1.9.0","4.1.10.0").replace("4.1.9v","4.1.10v").replace("4, 1, 9, 0","4, 1, 10, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("4.1.9v","4.1.10v").replace("4.1.9","4.1.10"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="4.1.10v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("4.1.10 patched")
