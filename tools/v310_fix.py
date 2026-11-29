import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            elif kind == "district_gate":
            self._enter_district(poi)
        elif kind == "bus_stop":
                z = z - W.W(poi.d) * 0.5 - 1.6''','''            elif kind == "district_gate":
                z = z - W.W(poi.d) * 0.5 - 2.0
                radius = 9.0
            elif kind == "bus_stop":
                z = z - W.W(poi.d) * 0.5 - 1.6''')
s=s.replace('''        elif kind == "bus_stop":
            self.screens.open(ui.bus_screen(self))
            self.state = "bus"''','''        elif kind == "bus_stop":
            self.screens.open(ui.bus_screen(self))
            self.state = "bus"
        elif kind == "district_gate":
            self._enter_district(poi)''')
p.write_text(s,encoding="utf-8")
print("fixed")
