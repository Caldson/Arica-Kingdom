import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("line_shot"):''','''        if CLI.get("resort_test"):
            self.resort_ticket = True
            self._enter_resort()
        if CLI.get("line_shot"):''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
if '"--resort-test"' not in s:
    s = s.replace('    parser.add_argument("--close-test", action="store_true")', '    parser.add_argument("--close-test", action="store_true")\n    parser.add_argument("--resort-test", action="store_true")')
    s = s.replace('    app.CLI["close_test"] = args.close_test', '    app.CLI["close_test"] = args.close_test\n    app.CLI["resort_test"] = args.resort_test')
    p.write_text(s, encoding="utf-8")
print("ok")
