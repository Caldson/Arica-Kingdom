import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            elif kind == "resort_dock":
            self._enter_resort()
        elif kind == "bus_stop":
                z = z - W.W(poi.d) * 0.5 - 1.6
                radius = 6.0''','''            elif kind == "bus_stop":
                z = z - W.W(poi.d) * 0.5 - 1.6
                radius = 6.0''')
s = s.replace('''        elif kind == "bus_stop":
            self.screens.open(ui.bus_screen(self))
            self.state = "bus"''','''        elif kind == "bus_stop":
            self.screens.open(ui.bus_screen(self))
            self.state = "bus"
        elif kind == "resort_dock":
            self._enter_resort()''')
p.write_text(s, encoding="utf-8")
print("fixed")
