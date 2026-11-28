import pathlib
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    app.CLI["size"] = (args.width, args.height)''','''    app.CLI["size"] = (args.width, args.height)
    app.GameApp.window_size = (args.width, args.height)''')
p.write_text(s, encoding="utf-8")
print("ok")
