import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if not CLI["no_city"]:
                self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)''','''        if not CLI["no_city"]:
                self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)''')
s = s.replace('''        g.render_post(self.exposure, 1.03)''','''        if self.frames == 10 and CLI["shot"]:
            glow_n = sum((c.vaos.get("glow", (0, 0, 0))[2] if c.vaos.get("glow") else 0) for c in self.visible_chunks)
            print("DEBUG night", round(float(g.night), 2), "glow", glow_n, "exposure", round(self.exposure, 2))
        g.render_post(self.exposure, 1.03)''')
p.write_text(s, encoding="utf-8")
print("ok")
