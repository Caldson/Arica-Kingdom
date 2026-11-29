import pathlib
p = pathlib.Path("src/arica/inventory.py")
s = p.read_text(encoding="utf-8")
s = s.replace('"luxury": (0.98, 0.84, 0.35),', '"luxury": (0.98, 0.84, 0.35),\n    "phone": (0.35, 0.55, 0.95),')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('if item is not None and getattr(item, "kind", "") == "phone":', 'if item is not None and item.get("kind") == "phone":')
s = s.replace('''            elif kind == "office":''','''            elif kind == "vehicle":
                z = z - W.W(poi.d) * 0.5 - 2.4
                radius = 6.0
            elif kind == "office":''')
s = s.replace('''        if CLI.get("line_shot"):''','''        if CLI.get("map_zoom"):
            self.map_zoom = float(CLI["map_zoom"])
            self.map_center = [float(CLI.get("map_cx", 0.0)), float(CLI.get("map_cz", 0.0))]
        if CLI.get("line_shot"):''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
if '"--map-zoom"' not in s:
    s = s.replace('    parser.add_argument("--line-shot", type=int, default=0)', '    parser.add_argument("--line-shot", type=int, default=0)\n    parser.add_argument("--map-zoom", type=float, default=0.0)\n    parser.add_argument("--map-cx", type=float, default=0.0)\n    parser.add_argument("--map-cz", type=float, default=0.0)')
    s = s.replace('    app.CLI["line_shot"] = args.line_shot', '    app.CLI["line_shot"] = args.line_shot\n    app.CLI["map_zoom"] = args.map_zoom\n    app.CLI["map_cx"] = args.map_cx\n    app.CLI["map_cz"] = args.map_cz')
    p.write_text(s, encoding="utf-8")
print("ok")
