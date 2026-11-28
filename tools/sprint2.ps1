import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("sprint_test"):
            self._sprint_probe = {"start": None, "frame": 0}
''', '''''')
s = s.replace('''        if CLI.get("sprint_test") and self.frames == 6:
            self.keys.add(K.W)
            self.keys.add(getattr(K, "LEFT_CTRL", K.LEFT_SHIFT))
            self._sprint_probe = {"start": self.player.pos.copy(), "frame": 6}
        if CLI.get("sprint_test") and self._sprint_probe.get("start") is not None and self.frames == 66:
            d = math.hypot(self.player.pos[0] - self._sprint_probe["start"][0],
                           self.player.pos[2] - self._sprint_probe["start"][2])
            print("SPRINTTEST distance %.2f m in %d frames (walk would be ~2.6 m/s)" % (d, 60))
''', '''''')
s = s.replace('''    def update_play(self, dt):
        p = self.player''','''    def update_play(self, dt):
        p = self.player
        if CLI.get("sprint_test"):
            if self.frames == 6:
                self.keys.add(self.wnd.keys.W)
                self.keys.add(getattr(self.wnd.keys, "LEFT_CTRL", self.wnd.keys.LEFT_SHIFT))
                self._sprint_probe = {"start": p.pos.copy(), "frame": 6}
            elif self._sprint_probe.get("start") is not None and self.frames == 66:
                d = math.hypot(p.pos[0] - self._sprint_probe["start"][0],
                               p.pos[2] - self._sprint_probe["start"][2])
                print("SPRINTTEST distance %.2f m in %d frames" % (d, 60))''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
if '"--sprint-test"' not in s:
    s = s.replace('    parser.add_argument("--load-test", action="store_true")', '    parser.add_argument("--load-test", action="store_true")\n    parser.add_argument("--sprint-test", action="store_true")')
    s = s.replace('    app.CLI["load_test"] = args.load_test', '    app.CLI["load_test"] = args.load_test\n    app.CLI["sprint_test"] = args.sprint_test')
    p.write_text(s, encoding="utf-8")
print("ok")
