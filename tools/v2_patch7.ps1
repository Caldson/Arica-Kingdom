import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self._cap_fps(frametime)''','''        if self.frames == 30 and CLI["shot"]:
            nb = self.bottles.nearest(self.player.pos, 99.0)
            print("DBGBOTTLES", len(self.bottles.visible), "nearest", None if nb is None else (round(nb[1], 1), round(nb[2], 1)),
                  "keys", len(self.chunks))
        self._cap_fps(frametime)''')
p.write_text(s, encoding="utf-8")
print("ok")
