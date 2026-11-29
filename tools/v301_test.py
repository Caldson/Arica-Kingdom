import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        if CLI.get("bus_test"):''','''        if CLI.get("taxi_test") and self.frames == 4:
            _poi = sorted(W.POIS, key=lambda q: (W.W(q.x) - p.pos[0]) ** 2 + (W.W(q.z) - p.pos[2]) ** 2)[2]
            self._start_taxi(_poi)
        if CLI.get("bus_test"):''')
p.write_text(s,encoding="utf-8")
p=pathlib.Path("src/main.py"); s=p.read_text(encoding="utf-8")
if '"--taxi-test"' not in s:
    s=s.replace('    parser.add_argument("--title-esc-test", action="store_true")','    parser.add_argument("--title-esc-test", action="store_true")\n    parser.add_argument("--taxi-test", action="store_true")')
    s=s.replace('    app.CLI["title_esc_test"] = args.title_esc_test','    app.CLI["title_esc_test"] = args.title_esc_test\n    app.CLI["taxi_test"] = args.taxi_test')
    p.write_text(s,encoding="utf-8")
print("ok")
