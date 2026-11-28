import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("fullscreen"):''','''        if CLI.get("worldmap") and self.playing:
            self.state = "worldmap"
        if CLI.get("fullscreen"):''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--auto-e", action="store_true")', '    parser.add_argument("--auto-e", action="store_true")\n    parser.add_argument("--worldmap", action="store_true")')
s = s.replace('    app.CLI["auto_e"] = args.auto_e', '    app.CLI["auto_e"] = args.auto_e\n    app.CLI["worldmap"] = args.worldmap')
p.write_text(s, encoding="utf-8")
print("ok")
