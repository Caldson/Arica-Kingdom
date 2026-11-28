import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("worldmap") and self.playing:''','''        if CLI.get("line_shot"):
            _n = int(CLI["line_shot"])
            _st = W.ALL_LINES[_n]["stations"][0]
            self.current_line = _n
            self.current_station = _st.name
            self.ticket = True
            self.ticket_line = _n
            self.metro.trains[(_st.name, _n)] = metro_mod.Train(_st.name, _n)
            self._enter_platform()
        if CLI.get("worldmap") and self.playing:''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
if '"--line-shot"' not in s:
    s = s.replace('    parser.add_argument("--platform-shot", action="store_true")', '    parser.add_argument("--platform-shot", action="store_true")\n    parser.add_argument("--line-shot", type=int, default=0)')
    s = s.replace('    app.CLI["platform_shot"] = args.platform_shot', '    app.CLI["platform_shot"] = args.platform_shot\n    app.CLI["line_shot"] = args.line_shot')
    p.write_text(s, encoding="utf-8")
print("ok")
