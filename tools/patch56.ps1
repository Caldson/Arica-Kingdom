import pathlib
p = pathlib.Path("src/arica/text.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            prev = self.img.crop((ax, ay, ax + cw, ay + chh))
            if prev.getbbox() is not None:
                print("ATLAS OVERLAP", repr(ch), px, (ax, ay, cw, chh), "existing bbox", prev.getbbox())
            self.img.paste(tile, (ax, ay))''','''            self.img.paste(tile, (ax, ay))''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
start = s.index('        if CLI.get("debug_text"):')
end = s.index('        if self.help:', start)
s = s[:start] + s[end:]
s = s.replace('''        self.draw_hud(frametime)
        self.screens.draw(self.ui, self)
        if CLI.get("debug_text") and self.frames == 5:
            for i in range(self.ui.text_n):
                r = self.ui.text_arr["rect"][i]
                if 345 <= r[1] <= 370 and r[0] > 195:
                    print("NEAR", [round(float(v), 1) for v in r],
                          [round(float(v), 3) for v in self.ui.text_arr["color"][i]],
                          [round(float(v), 3) for v in self.ui.text_arr["uv"][i]])''','''        self.draw_hud(frametime)
        self.screens.draw(self.ui, self)''')
p.write_text(s, encoding="utf-8")
print("ok")
