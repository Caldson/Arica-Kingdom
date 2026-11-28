import pathlib
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--height", type=float, default=14.0)\n', '    parser.add_argument("--cam-height", type=float, default=14.0)\n')
s = s.replace('    app.CLI["height"] = args.height', '    app.CLI["height"] = args.cam_height')
p.write_text(s, encoding="utf-8")
print("ok")
