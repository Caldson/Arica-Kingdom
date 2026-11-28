import pathlib
p = pathlib.Path("src/arica/loot.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.visible = vis''','''        self.visible = vis
        if getattr(self, "test_spawn", False):
            import math as _m
            fx = player_pos[0] + _m.sin(0.0) * 0
            self.visible.append(("TEST", player_pos[0] + 0.0, player_pos[2] + 6.0))''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.bottles = BottleField(self.gfx)''','''        self.bottles = BottleField(self.gfx)
        self.bottles.test_spawn = bool(CLI.get("bottle_test"))''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--debug-fps", action="store_true")', '    parser.add_argument("--debug-fps", action="store_true")\n    parser.add_argument("--bottle-test", action="store_true")')
s = s.replace('    app.CLI["debug_fps"] = args.debug_fps', '    app.CLI["debug_fps"] = args.debug_fps\n    app.CLI["bottle_test"] = args.bottle_test')
p.write_text(s, encoding="utf-8")
print("ok")
