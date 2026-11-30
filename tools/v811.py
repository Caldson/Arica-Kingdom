import pathlib, json
p=pathlib.Path("src/main.py"); s=p.read_text(encoding="utf-8")
if '"--hide-player"' not in s:
    s=s.replace('    parser.add_argument("--hide-hud", action="store_true")','    parser.add_argument("--hide-hud", action="store_true")\n    parser.add_argument("--hide-player", action="store_true")')
    s=s.replace('    app.CLI["hide_hud"] = args.hide_hud','    app.CLI["hide_hud"] = args.hide_hud\n    app.CLI["hide_player"] = args.hide_player')
    p.write_text(s,encoding="utf-8")
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    def draw_player(self, dt):''','''    def draw_player(self, dt):
        if CLI.get("hide_player"):
            return''')
p.write_text(s,encoding="utf-8")
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "8.1.0v"','GAME_VERSION = "8.1.1v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("8.1.0.0","8.1.1.0").replace("8.1.0v","8.1.1v").replace("8, 1, 0, 0","8, 1, 1, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("8.1.0v","8.1.1v").replace("8.1.0","8.1.1"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="8.1.1v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("8.1.1")
