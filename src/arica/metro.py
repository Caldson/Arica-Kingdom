"""Metro lines: timetable, trains, tickets and rides (line 1 + DLC lines 2-6)."""
from __future__ import annotations

from . import world as W

FIRST_TRAIN = "6:00"
LAST_TRAIN = "22:00"
HEADWAY_SECONDS = 75.0
DWELL_SECONDS = 26.0
RIDE_SECONDS = 26.0
FARE = 1.0


def line_info(line: int):
    return W.ALL_LINES.get(line, W.ALL_LINES[1])


def line_name(line: int):
    return "1号线" if line == 1 else f"{line}号线"


def stations_of(line: int):
    return [s for s in line_info(line)["stations"] if s.open]


class Train:
    def __init__(self, station, line=1, direction=1):
        self.station = station
        self.line = line
        self.direction = direction
        self.state = "dwell"              # dwell -> depart -> gone
        self.timer = DWELL_SECONDS
        self.door_open = True

    def update(self, dt):
        self.timer -= dt
        if self.state == "dwell" and self.timer <= 0:
            self.state = "depart"
            self.door_open = False
            self.timer = 3.0
        elif self.state == "depart" and self.timer <= 0:
            self.state = "gone"


class Metro:
    def __init__(self, clock):
        self.clock = clock
        self.trains = {}                  # (line, station) -> Train
        self.timers = {}
        self.dirs = {line: 1 for line in W.ALL_LINES}
        for line, info in W.ALL_LINES.items():
            for i, st in enumerate(info["stations"]):
                if st.open:
                    base = 18.0 + (i % 5) * 7.0
                    self.timers[(line, st.name, 1)] = base
                    self.timers[(line, st.name, -1)] = base + HEADWAY_SECONDS * 0.5

    def running(self):
        h = self.clock.hour
        return 6.0 <= h < 22.0

    def _key(self, station, line=1):
        return (int(line), station)

    def next_train_in(self, station, line=1):
        t = self.trains.get(self._key(station, line))
        if t is not None and t.state == "dwell":
            return 0.0
        vals = [max(0.0, self.timers.get((int(line), station, d), 0.0)) for d in (1, -1)]
        return min(vals) if vals else 0.0

    def tick(self, dt):
        if not self.running():
            return
        for key in list(self.timers.keys()):
            self.timers[key] -= dt
            if self.timers[key] <= 0:
                self.timers[key] = HEADWAY_SECONDS
                line, station, d = key
                self.trains[(line, station)] = Train(station, line, d)
        for key, tr in list(self.trains.items()):
            tr.update(dt)
            if tr.state == "gone":
                del self.trains[key]

    def train_at(self, station, line=1):
        t = self.trains.get(self._key(station, line))
        if t is not None and t.state == "dwell":
            return t
        return None

    def next_station(self, station, line=1, direction=1):
        sts = [s.name for s in stations_of(line)]
        if station not in sts:
            return None
        i = sts.index(station) + (1 if direction > 0 else -1)
        if i < 0 or i >= len(sts):
            return None
        return sts[i]

    def terminal_name(self, line=1, direction=1):
        sts = [s.name for s in stations_of(line)]
        if not sts:
            return ""
        return sts[-1] if direction > 0 else sts[0]

    def ride_to(self, from_station, line=1):
        sts = stations_of(line)
        names = [s.name for s in sts]
        if from_station not in names or len(names) < 2:
            return None, 0
        i = names.index(from_station)
        return names[(i + 1) % len(names)], 2

    def status_text(self, station, line=1):
        if not self.running():
            return f"{line_name(line)} 末班车已发（6:00–22:00）"
        t = self.train_at(station, line)
        if t is not None:
            return "列车已到站 · 车门开启" if t.door_open else "列车即将离站"
        n = int(self.next_train_in(station, line)) + 1
        return f"下一班列车约 {n} 秒到站"
