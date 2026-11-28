import pathlib
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace("from .city import Builder, City", "from .city import Builder, City\nfrom .badges import add_line_badge")
# StationHall
s = s.replace('''class StationHall(Interior):
    kind = "station"

    def __init__(self, gfx, station):
        self.station = station
        self.title = station if isinstance(station, str) else station.name
        super().__init__(gfx)''','''class StationHall(Interior):
    kind = "station"

    def __init__(self, gfx, station, line=1):
        self.station = station
        self.line = int(line)
        name = station if isinstance(station, str) else station.name
        self.title = f"{name} · {self.line}号线站厅"
        super().__init__(gfx)''')
s = s.replace('''        b.box_i(-6.0, 3.5, -d * 0.5 + 0.2, 10.0, 0.8, 0.08, (0.12, 0.18, 0.24), emissive=0.4)
        line1_badge(b, -10.2, 3.5, -d * 0.5 + 0.13, 0.78, 0.05)
        b.box_i(-4.0, 3.5, -d * 0.5 + 0.14, 5.6, 0.10, 0.03, LINE1_RED, emissive=0.6)''','''        b.box_i(-6.0, 3.5, -d * 0.5 + 0.2, 10.0, 0.8, 0.08, (0.12, 0.18, 0.24), emissive=0.4)
        add_line_badge(b, -10.2, 3.5, -d * 0.5 + 0.13, self.line, 0.78, 0.05)
        b.box_i(-4.0, 3.5, -d * 0.5 + 0.14, 5.6, 0.10, 0.03,
                W.LINE_COLORS.get(self.line, LINE1_RED), emissive=0.6)''')
# Platform
s = s.replace('''    def __init__(self, gfx, station, line=1, train_state=None):
        self.station = station
        self.line = line''','''    def __init__(self, gfx, station, line=1, train_state=None):
        self.station = station
        self.line = int(line)''')
s = s.replace('''        for x in (-30, 0, 30):
            b.box_i(x, 3.6, 1.0, 9.0, 1.0, 0.12, (0.12, 0.18, 0.24), emissive=0.4)
            line1_badge(b, x - 4.0, 3.6, 0.93, 0.78, 0.05)
            b.box_i(x + 0.4, 3.6, 0.94, 6.2, 0.12, 0.03, LINE1_RED, emissive=0.6)''','''        lcol = W.LINE_COLORS.get(self.line, LINE1_RED)
        for x in (-30, 0, 30):
            b.box_i(x, 3.6, 1.0, 9.0, 1.0, 0.12, (0.12, 0.18, 0.24), emissive=0.4)
            add_line_badge(b, x - 4.0, 3.6, 0.93, self.line, 0.78, 0.05)
            b.box_i(x + 0.4, 3.6, 0.94, 6.2, 0.12, 0.03, lcol, emissive=0.6)''')
s = s.replace('''            for i in range(9):
                x = -40.0 + i * 10.0
                line1_badge(b, x - 2.2, 1.85, -3.30, 0.55, 0.05)''','''            for i in range(9):
                x = -40.0 + i * 10.0
                add_line_badge(b, x - 2.2, 1.85, -3.30, self.line, 0.55, 0.05)''')
s = s.replace('b.box_i(0, 0.95, -3.32, 96.0, 0.28, 0.06, (0.18, 0.46, 0.86), emissive=0.35)',
              'b.box_i(0, 0.95, -3.32, 96.0, 0.28, 0.06, lcol, emissive=0.35)')
s = s.replace('b.box_i(0, 2.0, -3.34, 20.0, 0.35, 0.05, (0.95, 0.80, 0.30), emissive=0.5)',
              'b.box_i(0, 2.0, -3.34, 20.0, 0.35, 0.05, lcol, emissive=0.5)')
# TrainCar
s = s.replace('''class TrainCar(Interior):
    kind = "train"
    title = "列车车厢"

    def build(self):''','''class TrainCar(Interior):
    kind = "train"
    title = "列车车厢"

    def __init__(self, gfx, line=1):
        self.line = int(line)
        super().__init__(gfx)

    def build(self):''')
s = s.replace('''        for side in (-1, 1):
            b.box_i(0, 0.45, side * 0.85, w * 0.86, 0.16, 0.9, (0.24, 0.42, 0.62))''','''        lcol = W.LINE_COLORS.get(self.line, (0.24, 0.42, 0.62))
        for side in (-1, 1):
            b.box_i(0, 0.45, side * 0.85, w * 0.86, 0.16, 0.9, lcol)''')
# wrappers
s = s.replace('''def build_station_hall(gfx, station):
    return StationHall(gfx, station)''','''def build_station_hall(gfx, station, line=1):
    return StationHall(gfx, station, line)''')
s = s.replace('''def build_platform(gfx, station, train_state=None):
    return StationPlatform(gfx, station, train_state=train_state)''','''def build_platform(gfx, station, train_state=None, line=1):
    return StationPlatform(gfx, station, line=line, train_state=train_state)''')
s = s.replace('''def build_train(gfx):
    return TrainCar(gfx)''','''def build_train(gfx, line=1):
    return TrainCar(gfx, line)''')
p.write_text(s, encoding="utf-8")
print("interiors line-aware")
