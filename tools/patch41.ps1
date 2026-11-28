import pathlib
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.station = station
        self.title = station.name
        super().__init__(gfx)''','''        self.station = station
        self.title = station if isinstance(station, str) else station.name
        super().__init__(gfx)''')
s = s.replace('''        self.station = station
        self.line = line
        self.title = f"{station.name} · {line}号线站台"''','''        self.station = station
        self.line = line
        sname = station if isinstance(station, str) else station.name
        self.title = f"{sname} · {line}号线站台"''')
p.write_text(s, encoding="utf-8")
print("ok")
