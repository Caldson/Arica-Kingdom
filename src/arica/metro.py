"""Metro line 1: stations, timetable, train simulation, tickets and rides."""
from __future__ import annotations

import math
import random

from . import world as W

# Line 1 runs 三奇站 <-> 伊甸路站 for now; three further stations are under construction.
LINE1_OPEN = ["三奇站", "伊甸路站"]
LINE1_ALL = ["三奇站", "伊甸路站", "五区站", "北海道站", "雨特萨大学站"]

STATION_INFO = {
    "三奇站": {"line": 1, "x": 106, "z": -45, "exits": 4, "next": {"伊甸路站": 3}},
    "伊甸路站": {"line": 1, "x": 91, "z": 51, "exits": 5, "next": {"三奇站": 3}},
    "五区站": {"line": 1, "x": 100, "z": 120, "exits": 0, "next": {}},
    "北海道站": {"line": 1, "x": 120, "z": 180, "exits": 0, "next": {}},
    "雨特萨大学站": {"line": 1, "x": 140, "z": 226, "exits": 0, "next": {}},
}

FIRST_TRAIN = "6:00"
LAST_TRAIN = "22:00"
HEADWAY_SECONDS = 75.0     # every 75 real seconds a train arrives (compressed timetable)
DWELL_SECONDS = 26.0
RIDE_SECONDS = 26.0
FARE = 1.0


class Train:
    def __init__(self, station, direction):
        self.station = station
        self.direction = direction        # +1 towards 伊甸路, -1 towards 三奇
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
        self.timer = 20.0                 # first train in 20 s
        self.trains = {}                  # station -> Train
        self.direction = 1
        self.ride = None
        self.last_announce = ""

    def running(self):
        h = self.clock.hour
        return 6.0 <= h < 22.0

    def next_train_in(self, station):
        t = self.trains.get(station)
        if t is not None and t.state == "dwell":
            return 0.0
        return max(0.0, self.timer)

    def tick(self, dt):
        if self.running():
            self.timer -= dt
            if self.timer <= 0:
                self.timer = HEADWAY_SECONDS
                station = "三奇站" if self.direction > 0 else "伊甸路站"
                self.trains[station] = Train(station, self.direction)
                self.direction *= -1
        for st, tr in list(self.trains.items()):
            tr.update(dt)
            if tr.state == "gone":
                del self.trains[st]

    def train_at(self, station):
        t = self.trains.get(station)
        if t is not None and t.state == "dwell":
            return t
        return None

    def ride_to(self, from_station):
        if from_station == "三奇站":
            return "伊甸路站", 3
        if from_station == "伊甸路站":
            return "三奇站", 3
        return None, 0

    def status_text(self, station):
        if not self.running():
            return "今日末班车已发出（6:00—22:00）"
        t = self.train_at(station)
        if t is not None:
            return "列车已到站 · 车门开启" if t.door_open else "列车即将发车"
        n = int(self.next_train_in(station)) + 1
        return f"下一班列车约 {n} 秒后到站"
