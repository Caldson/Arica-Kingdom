import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    "height": 14.0,\n}', '    "height": 14.0,\n    "no_city": False,\n}')
s = s.replace('''        self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)''','''        if not CLI["no_city"]:
            self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)
        if self.frames == 1:
            print("DEBUG has_shadow", g.has_shadow, "rt", g.rt, "chunks", len(self.visible_chunks),
                  "landmarks", len(self.visible_landmarks), "night", g.night, "fog", g.fog_density)''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--grant-all", action="store_true")', '    parser.add_argument("--no-city", action="store_true")\n    parser.add_argument("--grant-all", action="store_true")')
s = s.replace('    app.CLI["grant_all"] = args.grant_all', '    app.CLI["grant_all"] = args.grant_all\n    app.CLI["no_city"] = args.no_city')
p.write_text(s, encoding="utf-8")
print("ok")
