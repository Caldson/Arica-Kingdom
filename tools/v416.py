import pathlib
p=pathlib.Path("src/arica/metro.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        for line, info in W.ALL_LINES.items():
            for i, st in enumerate(info["stations"]):
                if st.open:
                    self.timers[(line, st.name)] = 18.0 + (i % 5) * 7.0''','''        for line, info in W.ALL_LINES.items():
            for i, st in enumerate(info["stations"]):
                if st.open:
                    base = 18.0 + (i % 5) * 7.0
                    self.timers[(line, st.name, 1)] = base
                    self.timers[(line, st.name, -1)] = base + HEADWAY_SECONDS * 0.5''')
s=s.replace('''    def next_train_in(self, station, line=1):
        t = self.trains.get(self._key(station, line))
        if t is not None and t.state == "dwell":
            return 0.0
        return max(0.0, self.timers.get(self._key(station, line), 0.0))''','''    def next_train_in(self, station, line=1):
        t = self.trains.get(self._key(station, line))
        if t is not None and t.state == "dwell":
            return 0.0
        vals = [max(0.0, self.timers.get((int(line), station, d), 0.0)) for d in (1, -1)]
        return min(vals) if vals else 0.0''')
s=s.replace('''        for key in list(self.timers.keys()):
            self.timers[key] -= dt
            if self.timers[key] <= 0:
                self.timers[key] = HEADWAY_SECONDS
                line, station = key
                d = self.dirs.get(line, 1)
                self.dirs[line] = -d
                self.trains[key] = Train(station, line, d)''','''        for key in list(self.timers.keys()):
            self.timers[key] -= dt
            if self.timers[key] <= 0:
                self.timers[key] = HEADWAY_SECONDS
                line, station, d = key
                self.trains[(line, station)] = Train(station, line, d)''')
p.write_text(s,encoding="utf-8")

p=pathlib.Path("src/arica/interiors.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        # platform edge safety line
        b.road_i(0, 0.05, -2.6, w, 0.35, 0, 1, 2, 2.0)''','''        # platform edge safety lines (both sides of the track pit)
        b.road_i(0, 0.05, -2.6, w, 0.35, 0, 1, 2, 2.0)
        b.road_i(0, 0.05, -10.0, w, 0.35, 0, 1, 2, 2.0)''')
p.write_text(s,encoding="utf-8")
print("metro timers + both yellow lines")
