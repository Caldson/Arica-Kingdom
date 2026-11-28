import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        w, h = ui.w, ui.h
        ui.begin()
        ui.panel(14, 12, 168, 30, (0.02, 0.03, 0.05, 0.62), 8)''','''        w, h = ui.w, ui.h
        ui.begin()
        if self.state == "worldmap":
            self.draw_worldmap(ui, w, h)
            return
        if self.state == "login":
            self.draw_login()
            return
        ui.panel(14, 12, 168, 30, (0.02, 0.03, 0.05, 0.62), 8)''')
s = s.replace('''        if self.state == "login":
            self.draw_login()
        if self.state == "worldmap":
            self.draw_worldmap(ui, w, h)
        if self.help:''','''        if self.help:''')
p.write_text(s, encoding="utf-8")
print("ok")
