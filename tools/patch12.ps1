import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            self.fly_pos = np.array([W.W(mx), 14.0, W.W(mz)], F32)''','''            height = float(CLI.get("height") or 14.0)
            self.fly_pos = np.array([W.W(mx), height, W.W(mz)], F32)''')
s = s.replace('''    "autoplay": False,
}''','''    "autoplay": False,
    "height": 14.0,
}''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    parser.add_argument("--grant-all", action="store_true")''','''    parser.add_argument("--height", type=float, default=14.0)
    parser.add_argument("--grant-all", action="store_true")''')
s = s.replace('''    app.CLI["frames"] = args.frames''','''    app.CLI["frames"] = args.frames
    app.CLI["height"] = args.height''')
p.write_text(s, encoding="utf-8")
print("ok")
