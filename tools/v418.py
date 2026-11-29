import pathlib, json
p=pathlib.Path("src/arica/city.py"); s=p.read_text(encoding="utf-8")
# remove duplicate per-chunk sidewalks (global road mesh already draws them)
s=s.replace('''                self._road_sidewalk(b, seg_start, seg_end, wz, width, horizontal=True)''','''''')
s=s.replace('''                self._road_sidewalk(b, seg_start, seg_end, wx, width, horizontal=False)''','''''')
# remove duplicate access-road surfaces (global mesh covers them); keep streetlights
s=s.replace('''                b.road_i(wx, 0.025, (a + e) * 0.5, width, e - a, 0, 2, 0, road["coord"])
                b.road_i(wx + width * 0.5 + 2.0, 0.15, (a + e) * 0.5, 3.0, e - a, 0, 1, 1, 1.0)
                b.road_i(wx - width * 0.5 - 2.0, 0.15, (a + e) * 0.5, 3.0, e - a, 0, 1, 1, 1.0)''','''''')
s=s.replace('''                b.road_i(wx, 0.025, (a + e) * 0.5, width, e - a, 0, 2, 0, road["coord"])
                b.road_i(wx + width * 0.5 + 2.0, 0.15, (a + e) * 0.5, 3.0, e - a, 0, 1, 1, 1.0)
                b.road_i(wx - width * 0.5 - 2.0, 0.15, (a + e) * 0.5, 3.0, e - a, 0, 1, 1, 1.0)''','''''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "4.1.7v"','GAME_VERSION = "4.1.8v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("4.1.7.0","4.1.8.0").replace("4.1.7v","4.1.8v").replace("4, 1, 7, 0","4, 1, 8, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("4.1.7v","4.1.8v").replace("4.1.7","4.1.8"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="4.1.8v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("4.1.8 patched")
