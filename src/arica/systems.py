"""Real-world clock, live weather, sky palette, survival and economy rules."""
from __future__ import annotations

import json
import math
import os
import threading
import time
import urllib.request
from dataclasses import dataclass
from datetime import datetime

import numpy as np

from . import config
from .mathx import clamp, lerp, normalize, smoothstep

F32 = np.float32


# ------------------------------------------------------------------ clock ----

class Clock:
    def __init__(self):
        self.now = datetime.now()
        self.hour = self.now.hour + self.now.minute / 60.0 + self.now.second / 3600.0
        self.minute_accum = 0.0
        self.last_sync = 0.0

    def tick(self, dt: float):
        # The clock follows the *real* local clock; we resync every few seconds.
        self.now = datetime.now()
        self.hour = self.now.hour + self.now.minute / 60.0 + self.now.second / 3600.0

    @property
    def day(self):
        return self.now.isoweekday()

    @property
    def weekday(self):
        return "一二三四五六日"[self.now.isoweekday() - 1]

    def text(self):
        return self.now.strftime("%H:%M")

    def date_text(self):
        return f"{self.now.month}月{self.now.day}日 周{self.weekday}"

    def minutes_now(self):
        return self.now.hour * 60 + self.now.minute + self.now.second / 60.0

    def hm(self, text):
        h, m = text.split(":")
        return int(h) * 60 + int(m)

    def is_open(self, open_text, close_text):
        m = self.minutes_now()
        a, b = self.hm(open_text), self.hm(close_text)
        if a <= b:
            return a <= m <= b
        return m >= a or m <= b


# ------------------------------------------------------------------ weather ---

WEATHER_CODES = {
    0: ("晴", "clear", 0.05),
    1: ("晴间多云", "clear", 0.25),
    2: ("多云", "cloudy", 0.55),
    3: ("阴", "overcast", 0.85),
    45: ("雾", "fog", 0.9),
    48: ("雾", "fog", 0.9),
    51: ("小毛毛雨", "rain", 0.55),
    53: ("毛毛雨", "rain", 0.6),
    55: ("毛毛雨", "rain", 0.65),
    56: ("冻雨", "rain", 0.7),
    57: ("冻雨", "rain", 0.7),
    61: ("小雨", "rain", 0.7),
    63: ("中雨", "rain", 0.8),
    65: ("大雨", "rain", 0.95),
    66: ("冻雨", "rain", 0.85),
    67: ("冻雨", "rain", 0.9),
    71: ("小雪", "snow", 0.6),
    73: ("中雪", "snow", 0.75),
    75: ("大雪", "snow", 0.9),
    77: ("雪", "snow", 0.6),
    80: ("阵雨", "rain", 0.65),
    81: ("阵雨", "rain", 0.75),
    82: ("强阵雨", "rain", 0.95),
    85: ("阵雪", "snow", 0.7),
    86: ("强阵雪", "snow", 0.9),
    95: ("雷阵雨", "thunder", 1.0),
    96: ("雷阵雨伴冰雹", "thunder", 1.0),
    99: ("强雷阵雨", "thunder", 1.0),
}


@dataclass
class WeatherState:
    label: str = "晴"
    kind: str = "clear"
    cloud: float = 0.15
    rain: float = 0.0
    wet: float = 0.0
    fog_boost: float = 0.0
    temperature: float = 22.0
    wind: float = 3.0
    source: str = "默认"
    updated: float = 0.0


class Weather:
    def __init__(self):
        self.state = WeatherState()
        self.lock = threading.Lock()
        self.thread = None
        self.lat, self.lon = 31.2304, 121.4737  # Shanghai fallback
        self.location_name = "上海"
        self._load()

    def _cache_path(self):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        d = os.path.join(base, "AricaKingdom")
        os.makedirs(d, exist_ok=True)
        return os.path.join(d, "weather.json")

    def _load(self):
        try:
            with open(self._cache_path(), "r", encoding="utf-8") as f:
                data = json.load(f)
            st = self.state
            st.label = data.get("label", st.label)
            st.kind = data.get("kind", st.kind)
            st.cloud = data.get("cloud", st.cloud)
            st.rain = data.get("rain", st.rain)
            st.wet = data.get("wet", st.wet)
            st.temperature = data.get("temperature", st.temperature)
            st.source = "缓存"
            self.lat = data.get("lat", self.lat)
            self.lon = data.get("lon", self.lon)
        except Exception:
            pass

    def _save(self):
        st = self.state
        try:
            with open(self._cache_path(), "w", encoding="utf-8") as f:
                json.dump({
                    "label": st.label, "kind": st.kind, "cloud": st.cloud,
                    "rain": st.rain, "wet": st.wet, "temperature": st.temperature,
                    "lat": self.lat, "lon": self.lon,
                }, f)
        except Exception:
            pass

    def start(self):
        if self.thread and self.thread.is_alive():
            return
        self.thread = threading.Thread(target=self._fetch, daemon=True)
        self.thread.start()

    def _get(self, url, timeout=5):
        req = urllib.request.Request(url, headers={"User-Agent": "AricaKingdom/0.1"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", "replace"))

    def _fetch(self):
        try:
            geo = self._get("http://ip-api.com/json/?fields=status,lat,lon,city", timeout=4)
            if geo.get("status") == "success":
                self.lat = float(geo["lat"])
                self.lon = float(geo["lon"])
                self.location_name = geo.get("city") or "本地"
        except Exception:
            pass
        try:
            url = ("https://api.open-meteo.com/v1/forecast?latitude=%.4f&longitude=%.4f"
                   "&current=weather_code,temperature_2m,wind_speed_10m,is_day&timezone=auto" % (self.lat, self.lon))
            data = self._get(url, timeout=6)
            cur = data.get("current") or {}
            code = int(cur.get("weather_code", 0))
            label, kind, intensity = WEATHER_CODES.get(code, ("多云", "cloudy", 0.5))
            with self.lock:
                st = self.state
                st.label = label
                st.kind = kind
                st.cloud = max(0.05, intensity)
                st.rain = 1.0 if kind in ("rain", "thunder") else (0.7 if kind == "snow" else 0.0)
                st.wet = 0.85 if kind in ("rain", "thunder") else (0.15 if kind == "snow" else 0.0)
                st.fog_boost = 0.025 if kind == "fog" else 0.0
                st.temperature = float(cur.get("temperature_2m", 22.0))
                st.wind = float(cur.get("wind_speed_10m", 3.0))
                st.source = "实时"
                st.updated = time.time()
            self._save()
        except Exception:
            with self.lock:
                self.state.source = "离线"

    def current(self):
        with self.lock:
            st = self.state
            return WeatherState(st.label, st.kind, st.cloud, st.rain, st.wet,
                                st.fog_boost, st.temperature, st.wind, st.source, st.updated)


# ------------------------------------------------------------------ sky ------

def sky_state(hour: float, weather: WeatherState):
    """Return lighting palette for a given real-world hour."""
    ang = (hour - 6.0) / 12.0 * math.pi
    elev = math.sin(ang) * 64.0
    az = math.radians((hour - 6.0) / 12.0 * 180.0 - 90.0)
    el = math.radians(elev)
    sun_dir = normalize((math.cos(el) * math.sin(az + math.pi * 0.5),
                         math.sin(el),
                         math.cos(el) * math.cos(az + math.pi * 0.5)))
    night = 1.0 - smoothstep(-8.0, 6.0, elev)
    golden = max(0.0, 1.0 - abs(elev) / 18.0) * (1.0 - night * 0.55)
    day = smoothstep(-2.0, 14.0, elev)

    day_zenith = np.array([0.16, 0.38, 0.74], F32)
    day_horizon = np.array([0.66, 0.80, 0.93], F32)
    night_zenith = np.array([0.010, 0.016, 0.042], F32)
    night_horizon = np.array([0.045, 0.058, 0.095], F32)
    gold_horizon = np.array([1.0, 0.55, 0.30], F32)
    gold_zenith = np.array([0.34, 0.32, 0.55], F32)

    zenith = night_zenith + (day_zenith - night_zenith) * day
    horizon = night_horizon + (day_horizon - night_horizon) * day
    zenith = zenith * (1 - golden * 0.45) + gold_zenith * golden * 0.45
    horizon = horizon * (1 - golden * 0.75) + gold_horizon * golden * 0.75

    sun_color = np.array([1.0, 0.96, 0.88], F32) * (1 - golden) + np.array([1.0, 0.55, 0.28], F32) * golden
    sun_strength = 1.05 * (0.25 + 0.75 * day) * (1.0 - 0.62 * weather.cloud)
    if weather.kind == "rain":
        sun_strength *= 0.5
    if weather.kind == "thunder":
        sun_strength *= 0.35
    sun_color = sun_color * sun_strength
    moon = np.array([0.55, 0.66, 1.0], F32)
    sun_color = sun_color * (1.0 - night * 0.45) + moon * (0.16 * night)

    sky_amb = np.array([0.095, 0.115, 0.165], F32) + (np.array([0.36, 0.45, 0.60], F32) -
                                                      np.array([0.095, 0.115, 0.165], F32)) * day
    ground_amb = np.array([0.085, 0.080, 0.080], F32) + (np.array([0.15, 0.14, 0.13], F32) -
                                                         np.array([0.045, 0.048, 0.060], F32)) * day
    fog = horizon * 0.82 + zenith * 0.18
    if weather.kind in ("rain", "overcast", "snow"):
        fog = fog * 0.82 + np.array([0.42, 0.46, 0.5], F32) * 0.25

    exposure = 1.12 - 0.22 * day + 0.12 * night
    if weather.kind in ("rain", "overcast", "snow"):
        exposure *= 0.9

    return {
        "sun_dir": sun_dir,
        "sun_color": sun_color,
        "sky_ambient": sky_amb,
        "ground_ambient": ground_amb,
        "fog_color": fog,
        "night": float(night),
        "day": float(day),
        "golden": float(golden),
        "zenith": zenith,
        "horizon": horizon,
        "sunset": gold_horizon,
        "sunset_amount": float(golden * 0.9),
        "cloud": weather.cloud,
        "exposure": float(exposure),
        "rain": weather.rain,
        "wet": weather.wet,
        "fog_boost": weather.fog_boost,
    }
