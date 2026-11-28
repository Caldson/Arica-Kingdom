import pathlib
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--autoplay", action="store_true")', '    parser.add_argument("--autoplay", action="store_true")\n    parser.add_argument("--play", action="store_true")')
s = s.replace('    app.CLI["autoplay"] = args.autoplay', '    app.CLI["autoplay"] = args.autoplay\n    app.CLI["play"] = args.play')
p.write_text(s, encoding="utf-8")
print("ok")
