"""Game application: window, world streaming, player, interiors, metro, HUD and screens."""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import sys
import threading
import time

import moderngl
import moderngl_window as mglw
import numpy as np

from . import config
from . import interiors
from .inventory import Inventory
from .loot import BottleField
from . import metro as metro_mod
from .traffic import Traffic
from . import systems
from . import ui
from . import world as W
from .actors import NPCManager, Pedestrian, Player, ThirdPersonCamera, move_player
from .city import City
from .gfx import Camera, Gfx
from .mathx import clamp, normalize, sphere_in_frustum
from .text import UIRenderer

F32 = np.float32

CLI = {
    "preset": "medium",
    "shot": "",
    "pos": None,
    "look": None,
    "hour": None,
    "weather": None,
    "frames": 45,
    "size": (1280, 720),
    "height": 14.0,
    "grant_all": False,
    "autoplay": False,
    "play": False,
    "no_city": False,
    "skip_road": False,
}


def _appdata_dir():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    d = os.path.join(base, "AricaKingdom")
    os.makedirs(d, exist_ok=True)
    return d


class GameApp(mglw.WindowConfig):
    gl_version = (3, 3)
    title = f"Arica Kingdom {config.GAME_VERSION}"
    window_size = CLI["size"]
    vsync = False
    resizable = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        K = self.wnd.keys
        GameApp._NUMBER_KEYS = {getattr(K, f"NUMBER_{i}"): i - 1 for i in range(1, 10)}
        try:
            # ESC is the pause key in this game, not a window exit shortcut.
            self.wnd.exit_key = None
            # We handle F11 ourselves (the backend would otherwise toggle twice).
            self.wnd.fullscreen_key = None
        except Exception:
            pass
        fw, fh = self._fb_size()
        self.gfx = Gfx(self.ctx, fw, fh)
        self.ui = UIRenderer(self.gfx)
        if CLI.get("gui_scale"):
            self.ui.set_gui_scale(float(CLI["gui_scale"]))
        if CLI.get("font_scale"):
            self.ui.set_font_scale(float(CLI["font_scale"]))
        self.ui.resize(fw, fh)
        self.clock = systems.Clock()
        self.weather = systems.Weather()
        self.weather.start()
        self.city = City(self.gfx)
        self.camera = Camera(fw, fh)
        self.chunks = {}
        self.keys = set()
        self.preset = CLI["preset"] if CLI["preset"] in config.QUALITY else "medium"
        self.yaw = -0.6
        self.pitch = -0.18
        self.fly_pos = np.array([0.0, 12.0, -40.0], F32)
        self.frames = 0
        self.fps = 0.0
        self.fps_accum = 0.0
        self.fps_count = 0
        self.shot_done = False
        self.debug_ui = False
        self.grant_all = CLI["grant_all"]
        self.owned_dlc = set()
        self.money = config.START_MONEY
        self.hp = config.START_HP
        self.hunger = config.START_HUNGER
        self.house_owned = False
        self.house_name = ""
        self.vehicle_battery = 100.0
        self.preset_radius = 200.0
        self.fullscreen = False
        self.font_size_label = "默认"
        self.gui_scale_label = "100%"
        self.checkpoint_pass = False
        self._saved_at = ""
        self._cloud_push_at = 0.0
        self._cloud_busy = False
        self._cloud_inbox = None
        self.render_engine = "OpenGL"
        self.aa_mode = "自动"
        self._probe_d = 0.0
        self._probe_t = 0.0
        self._probe_ms = 0.0
        self._st_start = None
        self.property_target = "东河小区"
        self.ticket = False
        self.bike = None
        self.job = None
        self.apply_preset(self.preset)
        self.forced_hour = float(CLI["hour"]) if CLI["hour"] is not None else None
        self.forced_weather = CLI["weather"] or None
        self.exposure = 1.0
        self.sky = None
        self.weather_now = self.weather.current()
        self.loading_frames = 0
        self.visible_chunks = []
        self.visible_landmarks = []
        self.player = Player()
        self.tpcam = ThirdPersonCamera(self.camera)
        self.npcs = NPCManager(self.gfx)
        self.inventory = Inventory()
        self.bottles = BottleField(self.gfx)
        self.show_mouse = False
        self.near_bottle = None
        self.minimap = True
        self.autosave_timer = 0.0
        self._save_warning = False
        self._last_w_press = 0.0
        self.sprint_tap = False
        self.sprinting = False
        self._sprint_probe = {"start": None}
        self.nearby = None
        self.prompt = ""
        self._interact_points = self._build_interact_points()
        self.traffic = Traffic(self.gfx)
        self.bus_ride = None
        self.toast = ""
        self.toast_timer = 0.0
        self.help = False
        self.screens = ui.Screens()
        self.metro = metro_mod.Metro(self.clock)
        self.mode = "city"
        self.resort_inside = False
        self.interior = None
        self.interior_title = ""
        self.return_pos = None
        self.return_yaw = 0.0
        self.current_station = None
        self.phone_owned = False
        self.resort_ticket = False
        self.resort_hotel_days = 0
        self.resort_inside = False
        self.vehicle = None
        self.riding = False
        self.vtx_balance = None
        self._balance_result = None
        self._balance_running = False
        self._topup_pending = None
        self._topup_checked = 0.0
        self.search_active = False
        self.search_text = ""
        self.search_results = []
        self.taxi_dest = None
        self.guest = False
        self.taxi_ride = None
        self.map_zoom = 1.0
        self.map_center = [0.0, 0.0]
        self._map_drag = None
        self._map_prev_mouse = False
        self.current_line = 1
        self.ticket_line = 0
        self.train_ride = None
        self.fade = 0.0
        self.playing = bool(CLI["play"])
        self.started = False
        self.state = "play" if self.playing else "title"
        self.account = None
        self.account_name = ""
        self.vtx_token = ""
        self.login = {"user": "", "pass": "", "field": "user", "busy": False, "error": "", "_result": None}
        self.require_login = not (CLI.get("no_login") or CLI.get("play") or CLI.get("shot"))
        if CLI.get("login_screen"):
            self.require_login = True
        if self.require_login:
            self.state = "login"
            self.playing = False
        self.frame_timer = 0.0
        self.saved_notice = 0.0
        self._load_entitlements()
        if not self.require_login:
            self._load_save()
        if self.playing:
            self._setup_player_from_cli()
        else:
            self._setup_camera_from_cli()
        if not CLI["shot"]:
            self._apply_mouse_mode()
        try:
            self.wnd.close_func = self._on_close
        except Exception:
            pass
        try:
            self.wnd.vsync = False
        except Exception:
            pass
        if CLI.get("save_test"):
            self.player.pos = np.array([W.W(20.0), 0.0, W.W(30.0)], F32)
            self.player.money = 777.0
            self.hp = 55.0
            self.player.hp = 55.0
            self.house_owned = True
            self.inventory.add("空瓶子", "bottle", 0.0, 3)
            self._write_save(silent=True)
            print("SAVETEST", self._save_path(), self.player.money, self.house_owned,
                  self.inventory.bottle_count())
        if CLI.get("load_test"):
            ok = self._load_save(force=True)
            print("LOADTEST", ok, self.player.money, self.player.hp, self.house_owned,
                  self.inventory.bottle_count(), self.player.map_pos)
        if CLI.get("platform_shot"):
            self.current_station = "三奇站"
            self.ticket = True
            self.metro.trains[(1, "三奇站")] = metro_mod.Train("三奇站", 1)
            self._enter_platform()
        if CLI.get("fake_library"):
            self._apply_entitlements([x.strip() for x in CLI["fake_library"].split(",") if x.strip()])
        if CLI.get("map_zoom"):
            self.map_zoom = float(CLI["map_zoom"])
            self.map_center = [float(CLI.get("map_cx", 0.0)), float(CLI.get("map_cz", 0.0))]
        if CLI.get("resort_test"):
            self.resort_ticket = True
            self._enter_resort()
        if CLI.get("line_shot"):
            _n = int(CLI["line_shot"])
            _st = W.ALL_LINES[_n]["stations"][0]
            self.current_line = _n
            self.current_station = _st.name
            self.ticket = True
            self.ticket_line = _n
            self.metro.trains[(_n, _st.name)] = metro_mod.Train(_st.name, _n)
            self._enter_platform()
        if CLI.get("worldmap") and self.playing:
            self.state = "worldmap"
        if CLI.get("fullscreen"):
            try:
                self.wnd.fullscreen = True
            except Exception:
                pass
        if not self.playing and not CLI["shot"] and not self.require_login:
            self.screens.open(ui.title_screen(self))
        if CLI.get("enter"):
            self._debug_enter(CLI["enter"])
        if CLI.get("bottles") and int(CLI["bottles"]) > 0:
            self.inventory.add("空瓶子", "bottle", 0.0, int(CLI["bottles"]))
        if CLI.get("screen"):
            self._debug_screen(CLI["screen"])

    _NUMBER_KEYS = {}

    # ------------------------------------------------------------------ setup
    def _setup_camera_from_cli(self):
        if CLI["pos"]:
            mx, mz = CLI["pos"]
            self.fly_pos = np.array([W.W(mx), float(CLI["height"] or 14.0), W.W(mz)], F32)
        if CLI["look"]:
            lx, lz = CLI["look"]
            self.yaw = math.atan2(W.W(lx) - self.fly_pos[0], W.W(lz) - self.fly_pos[2])
            self.pitch = -0.12

    def _setup_player_from_cli(self):
        p = self.player
        if CLI["pos"]:
            p.pos = np.array([W.W(CLI["pos"][0]), 0.0, W.W(CLI["pos"][1])], F32)
        if CLI["look"]:
            dx = W.W(CLI["look"][0]) - p.pos[0]
            dz = W.W(CLI["look"][1]) - p.pos[2]
            p.cam_yaw = math.atan2(dx, dz)
            p.yaw = p.cam_yaw
        p.hp = self.hp
        p.hunger = self.hunger
        p.money = self.money
        self.fly_pos = p.pos.copy()

    def apply_preset(self, name):
        q = config.QUALITY[name]
        old_density = getattr(self.gfx, "density", None)
        self.preset = name
        g = self.gfx
        g.quality = name
        g.set_render_scale(q["render_scale"])
        g.fog_density = q["fog_density"]
        g.bloom = q["bloom"]
        g.lod = q["lod"]
        g.density = q["density"]
        g.set_shadow_size(q["shadow_size"])
        g.has_shadow = q["shadows"] and self.shadows_owned()
        g.rt = q.get("reflections", True) and self.rt_owned() and name != "low"
        if g.rt:
            g.ensure_reflection()
        self.detail_radius = q["detail_radius"]
        self.view_radius = q["radius"]
        self.fps_cap = q["fps_cap"]
        self.npc_radius = q["npc_radius"]
        self.npc_count = q["npc_count"]
        # street furniture density is baked into chunks: rebuild them on change
        if old_density is not None and abs(old_density - q["density"]) > 1e-3 and getattr(self, "chunks", None):
            for chunk in self.chunks.values():
                self.city.release_chunk(chunk)
            self.chunks.clear()

    def shadows_owned(self):
        return self.grant_all or ("arica-kingdom-dlc-shadows" in self.owned_dlc)

    def rt_owned(self):
        return self.grant_all or ("arica-kingdom-dlc-raytracing" in self.owned_dlc)

    # ------------------------------------------------------------------ save
    def _save_path(self):
        name = self.account or "guest"
        safe = re.sub(r"[^0-9A-Za-z_.\-]", "_", name)[:48] or "guest"
        return os.path.join(_appdata_dir(), f"save_{safe}.json")

    def _ent_path(self):
        return os.path.join(_appdata_dir(), "entitlements.json")

    def _load_entitlements(self):
        for path in (self._ent_path(), os.path.join(os.path.dirname(sys.argv[0]), "entitlements.json")):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self.owned_dlc.update(data.get("dlc", []))
                elif isinstance(data, list):
                    self.owned_dlc.update(data)
            except Exception:
                pass

    def _save_entitlements(self):
        try:
            with open(self._ent_path(), "w", encoding="utf-8") as f:
                json.dump({"dlc": sorted(self.owned_dlc)}, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    @staticmethod
    def _salvage_save(text):
        """Best-effort read of a truncated save file (killed mid-write)."""
        out = {}
        for key in ("money", "hp", "hunger"):
            m = re.search(r'"%s"\s*:\s*(-?[0-9.]+)' % key, text)
            if m:
                out[key] = float(m.group(1))
        m = re.search(r'"house"\s*:\s*(true|false)', text)
        if m:
            out["house"] = m.group(1) == "true"
        m = re.search(r'"pos"\s*:\s*\[\s*(-?[0-9.]+)\s*,\s*(-?[0-9.]+)', text)
        if m:
            out["pos"] = [float(m.group(1)), float(m.group(2))]
        m = re.search(r'"inv"\s*:\s*(\[.*?\])', text, re.S)
        if m:
            try:
                out["inv"] = json.loads(m.group(1))
            except Exception:
                pass
        return out

    def _read_save_file(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
        except Exception:
            return None
        try:
            data = json.loads(text)
            return data if isinstance(data, dict) else None
        except Exception:
            data = self._salvage_save(text)
            if data:
                print("SAVE salvaged", path, sorted(data))
                self._save_warning = True
                return data
            return None

    def _load_save(self, force=False):
        if (CLI["shot"] or CLI["play"]) and not force:
            return False
        path = self._save_path()
        candidates = [path, path + ".bak", os.path.join(_appdata_dir(), "save.json"),
                      os.path.join(_appdata_dir(), "save.json.bak")]
        for cand in candidates:
            data = self._read_save_file(cand)
            if not data:
                continue
            try:
                self.money = float(data.get("money", self.money))
                self.hp = float(data.get("hp", self.hp))
                self.hunger = float(data.get("hunger", self.hunger))
                self.house_owned = bool(data.get("house", False))
                self.house_name = str(data.get("house_name", "") or "")
                self._saved_at = str(data.get("saved_at", "") or "")
                _veh = data.get("vehicle")
                if isinstance(_veh, dict) and _veh.get("name"):
                    self.vehicle = {"name": str(_veh.get("name", "")),
                                    "speed": float(_veh.get("speed", 1.0)),
                                    "price": float(_veh.get("price", 0.0))}
                self.vehicle_battery = max(0.0, min(100.0, float(data.get("battery", 100.0))))
                self.resort_ticket = bool(data.get("resort_ticket", False))
                self.resort_hotel_days = int(data.get("resort_hotel_days", 0) or 0)
                self.owned_dlc.update(data.get("dlc", []))
                self.inventory.from_save(data.get("inv", []))
                self.bottles.taken.update(data.get("bottles", []))
                self.minimap = True
                pos = data.get("pos")
                if pos and len(pos) >= 2:
                    self.player.pos = np.array([W.W(float(pos[0])), 0.0, W.W(float(pos[1]))], F32)
                self.player.money = self.money
                self.player.hp = self.hp
                self.player.hunger = self.hunger
                self.autosave_timer = 0.0
                self._loaded_from = cand
                print("SAVE loaded", cand, "money", self.money, "pos", pos,
                      "inv", self.inventory.used_slots(), "house", self.house_owned)
                return True
            except Exception as exc:
                print("SAVE load error", cand, exc)
        print("SAVE none found", candidates)
        return False

    # ------------------------------------------------------------------ login
    def _start_login(self):
        if self.login["busy"]:
            return
        user = self.login["user"].strip()
        pw = self.login["pass"]
        if not user or not pw:
            self.login["error"] = "请输入 VTX 账号和密码"
            return
        self.login["busy"] = True
        self.login["error"] = ""
        self.login["_result"] = None
        print("LOGIN try", user)
        threading.Thread(target=self._login_worker, args=(user, pw), daemon=True).start()

    def _login_worker(self, user, pw):
        try:
            from . import vtx_sdk
            api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
            data = api.login(user, pw)
            acct = data.get("account") or {}
            cloud = None
            try:
                cloud = api.get_data("arica-kingdom")
            except Exception:
                cloud = None
            library = []
            try:
                me = api.me()
                acc0 = me.get("account") or {}
                for entry in (acc0.get("library") or []):
                    iid = entry.get("id") if isinstance(entry, dict) else entry
                    if iid:
                        library.append(str(iid))
                for dev in (acc0.get("xosDevices") or []) + ([acc0.get("xos")] if acc0.get("xos") else []):
                    if isinstance(dev, dict):
                        pid = str(dev.get("productId") or "")
                        if pid.startswith("arica-kingdom"):
                            library.append(pid)
            except Exception:
                library = []
            self.login["_result"] = ("ok", user, acct, data.get("token", ""), cloud, library)
        except Exception as exc:
            self.login["_result"] = ("err", str(exc))

    def _poll_login(self):
        res = self.login.get("_result")
        if not res:
            return
        self.login["_result"] = None
        self.login["busy"] = False
        if res[0] == "ok":
            _, user, acct, token, cloud, library = res
            self.account = user
            self.account_name = acct.get("username") or user
            self.vtx_token = token
            _gd = {}
            if isinstance(cloud, dict):
                _gd = cloud.get("gameData") if isinstance(cloud.get("gameData"), dict) else {}
                try:
                    self.owned_dlc.update(_gd.get("dlc", []))
                    self._save_entitlements()
                except Exception:
                    pass
            self._apply_entitlements(library)
            self._load_save()
            _cs = _gd.get("save")
            if isinstance(_cs, dict) and str(_cs.get("saved_at", "")) > str(self._saved_at or ""):
                try:
                    self._apply_save_dict(_cs)
                    self.toast = "已同步云端存档（比本地新）"
                except Exception as exc:
                    print("cloud apply failed", exc)
            else:
                self._cloud_push(force=True)
            self.player.money = self.money
            self.player.hp = self.hp
            self.player.hunger = self.hunger
            if self.player.pos[0] == 0 and self.player.pos[2] == 0:
                self.player.pos = np.array([W.W(0.0), 0.0, W.W(0.0)], F32)
            print("LOGIN ok", self.account_name)
            self.state = "title"
            self.playing = False
            self.screens.open(ui.title_screen(self))
            if getattr(self, "_save_warning", False):
                self.toast = "存档文件损坏，已尽量恢复（坐标可能回到出生点）"
            else:
                self.toast = f"已登录 {self.account_name} · 存档已绑定账号"
            self.toast_timer = 3.0
        else:
            self.login["error"] = res[1] or "登录失败"
            print("LOGIN err", self.login["error"])

    def _apply_save_dict(self, d):
        self.money = float(d.get("money", self.money))
        self.player.money = self.money
        self.hp = float(d.get("hp", self.hp))
        self.player.hp = self.hp
        self.hunger = float(d.get("hunger", self.hunger))
        self.player.hunger = self.hunger
        self.house_owned = bool(d.get("house", self.house_owned))
        self.house_name = str(d.get("house_name", self.house_name) or "")
        _veh = d.get("vehicle")
        if isinstance(_veh, dict) and _veh.get("name"):
            self.vehicle = {"name": str(_veh.get("name", "")),
                            "speed": float(_veh.get("speed", 1.0)),
                            "price": float(_veh.get("price", 0.0))}
        self.vehicle_battery = max(0.0, min(100.0, float(d.get("battery", 100.0))))
        try:
            self.owned_dlc.update([str(x) for x in (d.get("dlc") or [])])
        except Exception:
            pass
        _pos = d.get("pos")
        if isinstance(_pos, list) and len(_pos) >= 2:
            self.player.pos = np.array([W.W(float(_pos[0])), 0.0, W.W(float(_pos[1]))], F32)
            self.return_pos = None
        self.player.yaw = float(d.get("yaw", self.player.yaw))
        try:
            self.inventory.load_save(d.get("inv") or {})
        except Exception:
            pass
        self.ticket = bool(d.get("ticket", self.ticket))
        self.resort_ticket = bool(d.get("resort_ticket", self.resort_ticket))
        self.resort_hotel_days = int(d.get("resort_hotel_days", self.resort_hotel_days))
        self._saved_at = str(d.get("saved_at", "") or "")
        self._write_save(silent=True)

    def _cloud_payload(self):
        pos = self.player.pos if self.mode == "city" or self.return_pos is None else self.return_pos
        return {
            "version": config.GAME_VERSION,
            "saved_at": self._saved_at or time.strftime("%Y-%m-%d %H:%M:%S"),
            "money": round(float(self.player.money), 2),
            "hp": round(float(self.player.hp), 2),
            "hunger": round(float(self.player.hunger), 2),
            "house": bool(self.house_owned),
            "house_name": self.house_name,
            "vehicle": self.vehicle,
            "battery": round(float(getattr(self, "vehicle_battery", 100.0)), 1),
            "dlc": sorted(self.owned_dlc)[:60],
            "pos": [round(float(pos[0]) / W.S, 2), round(float(pos[2]) / W.S, 2)],
            "yaw": round(float(self.player.yaw), 3),
            "inv": self.inventory.to_save(),
            "ticket": bool(self.ticket),
            "resort_ticket": bool(self.resort_ticket),
            "resort_hotel_days": int(self.resort_hotel_days),
        }

    def _cloud_push(self, force=False):
        if getattr(self, "guest", False) or not getattr(self, "vtx_token", "") or self._cloud_busy:
            return
        if not force and time.time() - self._cloud_push_at < 8.0:
            return
        self._cloud_push_at = time.time()
        self._cloud_busy = True
        payload = self._cloud_payload()
        token = self.vtx_token

        def run():
            try:
                from . import vtx_sdk
                api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
                api.set_token(token)
                api.set_data("arica-kingdom", {"save": payload, "dlc": payload.get("dlc", [])})
            except Exception as exc:
                print("cloud push failed", exc)
            finally:
                self._cloud_busy = False

        import threading as _th
        _th.Thread(target=run, daemon=True).start()

    def _write_save(self, silent=False):
        if getattr(self, "guest", False):
            return
        pos = self.player.pos
        if self.mode != "city" and self.return_pos is not None:
            # indoors: store the street position you left from, not interior coords
            pos = self.return_pos
        _stamp = time.strftime("%Y-%m-%d %H:%M:%S")
        self._saved_at = _stamp
        data = {
            "version": config.GAME_VERSION,
            "account": self.account or "",
            "saved_at": _stamp,
            "money": round(float(self.player.money), 2),
            "hp": round(float(self.player.hp), 2),
            "hunger": round(float(self.player.hunger), 2),
            "house": bool(self.house_owned),
            "house_name": self.house_name,
            "vehicle": self.vehicle,
            "battery": round(float(getattr(self, "vehicle_battery", 100.0)), 1),
            "dlc": sorted(self.owned_dlc),
            "pos": [round(float(pos[0]) / W.S, 2), round(float(pos[2]) / W.S, 2)],
            "yaw": round(float(self.player.yaw), 3),
            "inv": self.inventory.to_save(),
            "bottles": sorted(self.bottles.taken)[:4000],
            "minimap": True,
            "ticket": bool(self.ticket),
            "resort_ticket": bool(self.resort_ticket),
            "resort_hotel_days": int(self.resort_hotel_days),
        }
        path = self._save_path()
        tmp = path + ".tmp"
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            if os.path.exists(path):
                try:
                    shutil.copy2(path, path + ".bak")
                except Exception:
                    pass
            os.replace(tmp, path)
            self.autosave_timer = 0.0
            if not silent:
                self.toast = "已保存 · 坐标 / 物品 / 钱财 / 房产"
                self.toast_timer = 2.2
            print("SAVE written", path, data["money"], data["pos"])
            self._cloud_push()
            return True
        except Exception as e:
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
            except Exception:
                pass
            if not silent:
                self.toast = "保存失败：%s" % e
                self.toast_timer = 3.0
            print("SAVE write error", e)
            return False

    def _on_close(self):
        try:
            if not CLI["shot"] and self.account:
                self._write_save(silent=True)
        except Exception:
            pass

    # ------------------------------------------------------------------ input
    def on_key_event(self, key, action, modifiers):
        K = self.wnd.keys
        if action == K.ACTION_PRESS:
            self.keys.add(key)
            self._on_press(key)
        elif action == K.ACTION_RELEASE:
            self.keys.discard(key)

    def _set_os_cursor(self, visible):
        try:
            import ctypes
            user32 = ctypes.windll.user32
            if visible:
                user32.SetCursor(user32.LoadCursorW(None, 32512))  # IDC_ARROW
            else:
                user32.SetCursor(None)
        except Exception:
            pass

    def _apply_mouse_mode(self):
        try:
            # Exclusive mode captures the mouse for camera look.
            self.wnd.mouse_exclusivity = not self.show_mouse
            self.wnd.cursor = bool(self.show_mouse)
        except Exception:
            pass
        self._set_os_cursor(self.show_mouse)

    def _toggle_mouse(self):
        self.show_mouse = not self.show_mouse
        self._apply_mouse_mode()
        self.toast = "鼠标：显示（可点 UI，视角不跟随）" if self.show_mouse else "鼠标：隐藏（视角锁定）"
        self.toast_timer = 2.0
        print("MOUSE visible", self.show_mouse)

    def _toggle_fullscreen(self):
        try:
            self.wnd.fullscreen = not bool(self.wnd.fullscreen)
            self.toast = "全屏" if self.wnd.fullscreen else "窗口模式"
            self.toast_timer = 1.4
        except Exception as exc:
            self.toast = f"切换全屏失败：{exc}"
            self.toast_timer = 2.5

    def _on_press(self, key):
        K = self.wnd.keys
        if self.state == "login" and key == K.F9 and not self.login.get("busy"):
            self._start_guest()
            return
        if self.search_active:
            if key == K.ESCAPE:
                self.search_active = False
                self.taxi_search = False
            elif key == K.BACKSPACE:
                self.search_text = self.search_text[:-1]
                self._search_update()
            elif key == K.ENTER:
                self._search_choose()
            return
        if self.search_active:
            if key == K.ESCAPE:
                self.search_active = False
                self.taxi_search = False
            elif key == K.BACKSPACE:
                self.search_text = self.search_text[:-1]
                self._search_update()
            elif key == K.ENTER:
                self._search_choose()
            return
        if self.search_active:
            pw2, ph2 = 560, 420
            px2, py2 = w / 2 - pw2 / 2, h / 2 - ph2 / 2
            ui.rect(0, 0, w, h, (0.01, 0.02, 0.04, 0.6))
            ui.panel(px2, py2, pw2, ph2, (0.03, 0.04, 0.06, 0.97), 14)
            ui.text("搜索地点（输入名称）", px2 + 24, py2 + 22, 20, (1.0, 0.92, 0.72, 1.0), bold=True, shadow=False)
            ui.rect(px2 + 24, py2 + 60, pw2 - 48, 44, (0.06, 0.08, 0.12, 1.0), 8)
            ui.text(self.search_text or "输入店名/站名/小区名…", px2 + 38, py2 + 72, 18,
                    (0.9, 0.95, 1.0, 1.0) if self.search_text else (0.45, 0.5, 0.58, 1.0), shadow=False)
            for i, poi in enumerate(self.search_results[:8]):
                yy = py2 + 120 + i * 32
                ui.text(poi.name, px2 + 30, yy, 15, (0.85, 0.9, 1.0, 1.0), shadow=False)
                ui.text(f"({poi.x:.0f}, {poi.z:.0f})", px2 + pw2 - 130, yy, 12, (0.6, 0.7, 0.85, 0.9), shadow=False)
            ui.text("Enter 选中   Esc 关闭", px2 + 24, py2 + ph2 - 30, 12, (0.6, 0.68, 0.8, 0.9), shadow=False)
        if self.bus_ride is not None:
            ui.rect(0, 0, w, 46, (0.04, 0.05, 0.07, 0.9))
            ui.rect(0, h - 170, w, 170, (0.05, 0.06, 0.08, 0.94))
            ui.rect(0, h - 170, w, 8, (0.35, 0.45, 0.55, 0.8))
            ui.text("公交车 · 车内第一人称", w / 2, 14, 14, (0.9, 0.95, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.bus_ride['name']} · {int(self.bus_ride['left'] + 1)} 秒", w / 2, h - 150, 13,
                    (0.75, 0.88, 1.0, 0.95), align="center", shadow=False)
            for _sx in (w * 0.18, w * 0.82):
                ui.rect(_sx - 3, 46, 6, h - 216, (0.10, 0.12, 0.16, 0.9))
        if self.taxi_ride is not None:
            ui.rect(0, h - 150, w, 150, (0.03, 0.035, 0.05, 0.92))
            ui.rect(0, h - 150, w, 6, (0.2, 0.3, 0.45, 0.9))
            ui.text("出租车 · 第一人称", w / 2, h - 132, 14, (0.85, 0.9, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.taxi_ride['name']} · {int(self.taxi_ride['left'] + 1)} 秒", w / 2, h - 110, 13,
                    (0.7, 0.85, 1.0, 0.95), align="center", shadow=False)
            for sx in (40, w - 40):
                ui.rect(sx - 8, 120, 8, h - 280, (0.08, 0.1, 0.14, 0.9))
        if self.state == "worldmap":
            if key in (K.P, K.ESCAPE):
                self.state = "play"
            return
        if key == K.W and self.playing and self.state == "play" and not self.screens.is_open():
            now = time.perf_counter()
            if now - self._last_w_press < 0.30:
                self.sprint_tap = True
            self._last_w_press = now
        if key == K.F5:
            if self.playing and self.account:
                self._write_save()
            return
        if key == K.P and self.playing and self.state == "play":
            self.state = "worldmap"
            return
        if key == K.F10:
            now = time.perf_counter()
            if now - getattr(self, "_last_f10", 0.0) > 0.35:
                self._last_f10 = now
                self._toggle_mouse()
            return
        if key == K.F11:
            now = time.perf_counter()
            if now - getattr(self, "_last_f11", 0.0) > 0.35:
                self._last_f11 = now
                self._toggle_fullscreen()
            return
        if self.state == "login":
            if key == K.ENTER:
                self._start_login()
            elif key == K.TAB:
                self.login["field"] = "pass" if self.login["field"] == "user" else "user"
            elif key == K.BACKSPACE:
                f = self.login["field"]
                self.login[f] = self.login[f][:-1]
            elif key == K.ESCAPE:
                self.wnd.close()
            return
        if self.screens.is_open():
            if key == K.UP:
                self.screens.move(-1)
            elif key == K.DOWN:
                self.screens.move(1)
            elif key == K.ENTER:
                self._activate_screen()
            elif key == K.ESCAPE:
                self._close_screen()
            return
        if key == K.ESCAPE:
            if self.state == "play":
                self._write_save(silent=True)
                self.screens.open(ui.pause_screen(self))
                self.state = "pause"
            elif self.state == "pause":
                self.screens.close()
                self.state = "play"
        elif key == K.P:
            if self.state == "worldmap":
                self._close_map()
        elif key in self._NUMBER_KEYS:
            self._use_hotbar(self._NUMBER_KEYS[key])
        elif key == K.F1:
            self.help = not self.help
        elif key == K.F2:
            order = ["low", "medium", "high"]
            nxt = order[(order.index(self.preset) + 1) % 3]
            self.apply_preset(nxt)
            self.toast = f"画质：{config.QUALITY[nxt]['label']}"
            self.toast_timer = 2.0
        elif key == K.F3:
            self.debug_ui = not self.debug_ui
        elif key == K.F4:
            if self.state in ("play", "pause"):
                self._sync_store_purchases()
                self.screens.open(ui.dlc_screen(self))
                self.state = "dlc"
        elif key == K.F7 and self.state in ("play", "pause"):
            self._city_screen()
        elif key == K.F12 and self.state in ("play", "pause"):
            self._texas_code()
        elif key == K.F5:
            self._write_save()
        elif key == K.ENTER:
            if self.state == "title":
                self.screens.close()
                self.state = "play"
                self.playing = True
                self.player.money = self.money
                self.player.hp = self.hp
                self.player.hunger = self.hunger
                self._set_mouse(True)
        elif key == K.V:
            if self.vehicle:
                self.riding = not self.riding
                p = self.player
                if self.riding:
                    _cols = self.colliders_at(p.pos)
                    _sx, _sz = self._safe_arrival(p.pos[0], p.pos[2], _cols, radius=0.6)
                    p.pos[0], p.pos[2] = _sx, _sz
                self.player.vehicle_speed = self.vehicle["speed"] if self.riding else 0.0
                self.toast = ("上车：" + self.vehicle["name"]) if self.riding else "下车"
                self.toast_timer = 1.8
        elif key == K.M and self.state == "play" and not self.screens.is_open():
            self.search_active = True
            self.search_text = ""
            self.search_results = []
        elif key == K.E and self.state == "play":
            if self.mode == "train" and self.train_ride:
                if self.train_ride["phase"] == "dwell":
                    self._alight()
                else:
                    self.toast = "列车运行中 · 到站后再按 E 下车"
                    self.toast_timer = 1.6
            else:
                self.interact()
        elif key in (K.NUMBER_1, K.NUMBER_2, K.NUMBER_3, K.NUMBER_4):
            # quick quality shortcuts
            name = {K.NUMBER_1: "low", K.NUMBER_2: "medium", K.NUMBER_3: "high"}.get(key)
            if name:
                self.apply_preset(name)
                self.toast = f"画质：{config.QUALITY[name]['label']}"
                self.toast_timer = 1.6

    def _use_hotbar(self, index):
        p = self.player
        item = self.inventory.slots[index] if 0 <= index < len(self.inventory.slots) else None
        if item is not None and item.get("kind") == "phone":
            self.inventory.selected = index
            self.screens.open(ui.phone_screen(self))
            self.state = "phone"
            return
        msg = self.inventory.use(index, p)
        self.inventory.selected = index
        self.money = p.money
        self.hp = p.hp
        self.hunger = p.hunger
        self.toast = msg
        self.toast_timer = 2.2

    def _pick_bottle(self, b):
        uid, x, z = b
        n = self.inventory.add("空瓶子", "bottle", 0.0, 1)
        if n == 0:
            self.toast = "物品栏已满 · 先去废品回收站卖掉一些"
            self.toast_timer = 2.4
            return
        self.bottles.take(uid)
        self.toast = f"拾取 空瓶子 ×{n}（回收站 $1.00/个）"
        self.toast_timer = 2.2

    def _set_mouse(self, exclusive):
        try:
            self.wnd.mouse_exclusivity = bool(exclusive)
        except Exception:
            pass

    def on_unicode_char_entered(self, char: str):
        if self.search_active:
            for ch in char:
                if ord(ch) >= 32:
                    self.search_text += ch
            self._search_update()
            return
        if self.state != "login" or self.login["busy"]:
            return
        for ch in char:
            if ord(ch) < 32 or ord(ch) == 127:
                continue
            f = self.login["field"]
            if len(self.login[f]) < 48:
                self.login[f] += ch
            self.login["error"] = ""

    def _pan_map(self, dx, dy):
        half = W.MAP_EXTENT * W.S / max(0.4, min(12.0, self.map_zoom))
        scale = 556.0 / (2 * half)
        k = max(0.35, self.ui.k)
        self.map_center[0] -= (dx / k) / scale
        self.map_center[1] += (dy / k) / scale
        lim = W.MAP_EXTENT * W.S
        self.map_center[0] = max(-lim, min(lim, self.map_center[0]))
        self.map_center[1] = max(-lim, min(lim, self.map_center[1]))

    def on_mouse_drag_event(self, x, y, dx, dy):
        if self.state == "worldmap" and self._map_drag:
            self._pan_map(dx, dy)

    def on_mouse_position_event(self, x, y, dx, dy):
        if self.search_active:
            if key == K.ESCAPE:
                self.search_active = False
                self.taxi_search = False
            elif key == K.BACKSPACE:
                self.search_text = self.search_text[:-1]
                self._search_update()
            elif key == K.ENTER:
                self._search_choose()
            return
        if self.search_active:
            pw2, ph2 = 560, 420
            px2, py2 = w / 2 - pw2 / 2, h / 2 - ph2 / 2
            ui.rect(0, 0, w, h, (0.01, 0.02, 0.04, 0.6))
            ui.panel(px2, py2, pw2, ph2, (0.03, 0.04, 0.06, 0.97), 14)
            ui.text("搜索地点（输入名称）", px2 + 24, py2 + 22, 20, (1.0, 0.92, 0.72, 1.0), bold=True, shadow=False)
            ui.rect(px2 + 24, py2 + 60, pw2 - 48, 44, (0.06, 0.08, 0.12, 1.0), 8)
            ui.text(self.search_text or "输入店名/站名/小区名…", px2 + 38, py2 + 72, 18,
                    (0.9, 0.95, 1.0, 1.0) if self.search_text else (0.45, 0.5, 0.58, 1.0), shadow=False)
            for i, poi in enumerate(self.search_results[:8]):
                yy = py2 + 120 + i * 32
                ui.text(poi.name, px2 + 30, yy, 15, (0.85, 0.9, 1.0, 1.0), shadow=False)
                ui.text(f"({poi.x:.0f}, {poi.z:.0f})", px2 + pw2 - 130, yy, 12, (0.6, 0.7, 0.85, 0.9), shadow=False)
            ui.text("Enter 选中   Esc 关闭", px2 + 24, py2 + ph2 - 30, 12, (0.6, 0.68, 0.8, 0.9), shadow=False)
        if self.bus_ride is not None:
            ui.rect(0, 0, w, 46, (0.04, 0.05, 0.07, 0.9))
            ui.rect(0, h - 170, w, 170, (0.05, 0.06, 0.08, 0.94))
            ui.rect(0, h - 170, w, 8, (0.35, 0.45, 0.55, 0.8))
            ui.text("公交车 · 车内第一人称", w / 2, 14, 14, (0.9, 0.95, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.bus_ride['name']} · {int(self.bus_ride['left'] + 1)} 秒", w / 2, h - 150, 13,
                    (0.75, 0.88, 1.0, 0.95), align="center", shadow=False)
            for _sx in (w * 0.18, w * 0.82):
                ui.rect(_sx - 3, 46, 6, h - 216, (0.10, 0.12, 0.16, 0.9))
        if self.taxi_ride is not None:
            ui.rect(0, h - 150, w, 150, (0.03, 0.035, 0.05, 0.92))
            ui.rect(0, h - 150, w, 6, (0.2, 0.3, 0.45, 0.9))
            ui.text("出租车 · 第一人称", w / 2, h - 132, 14, (0.85, 0.9, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.taxi_ride['name']} · {int(self.taxi_ride['left'] + 1)} 秒", w / 2, h - 110, 13,
                    (0.7, 0.85, 1.0, 0.95), align="center", shadow=False)
            for sx in (40, w - 40):
                ui.rect(sx - 8, 120, 8, h - 280, (0.08, 0.1, 0.14, 0.9))
        if self.state == "worldmap":
            if self._map_drag:
                self._pan_map(dx, dy)
            return
        if CLI["shot"] or self.show_mouse or self.state != "play" or self.screens.is_open():
            return
        self.player.cam_yaw -= dx * 0.0032
        self.player.cam_pitch = clamp(self.player.cam_pitch - dy * 0.0028, -1.15, 0.7)

    def _ui_mouse(self, x, y):
        fw, fh = self._fb_size()
        ww, wh = max(1, self.wnd.width), max(1, self.wnd.height)
        sx = x * (fw / ww)
        sy = y * (fh / wh)
        k = self.ui.k
        return (sx / k - self.ui.off[0], sy / k - self.ui.off[1])

    def on_mouse_scroll_event(self, x_offset, y_offset):
        if self.search_active:
            if key == K.ESCAPE:
                self.search_active = False
                self.taxi_search = False
            elif key == K.BACKSPACE:
                self.search_text = self.search_text[:-1]
                self._search_update()
            elif key == K.ENTER:
                self._search_choose()
            return
        if self.search_active:
            pw2, ph2 = 560, 420
            px2, py2 = w / 2 - pw2 / 2, h / 2 - ph2 / 2
            ui.rect(0, 0, w, h, (0.01, 0.02, 0.04, 0.6))
            ui.panel(px2, py2, pw2, ph2, (0.03, 0.04, 0.06, 0.97), 14)
            ui.text("搜索地点（输入名称）", px2 + 24, py2 + 22, 20, (1.0, 0.92, 0.72, 1.0), bold=True, shadow=False)
            ui.rect(px2 + 24, py2 + 60, pw2 - 48, 44, (0.06, 0.08, 0.12, 1.0), 8)
            ui.text(self.search_text or "输入店名/站名/小区名…", px2 + 38, py2 + 72, 18,
                    (0.9, 0.95, 1.0, 1.0) if self.search_text else (0.45, 0.5, 0.58, 1.0), shadow=False)
            for i, poi in enumerate(self.search_results[:8]):
                yy = py2 + 120 + i * 32
                ui.text(poi.name, px2 + 30, yy, 15, (0.85, 0.9, 1.0, 1.0), shadow=False)
                ui.text(f"({poi.x:.0f}, {poi.z:.0f})", px2 + pw2 - 130, yy, 12, (0.6, 0.7, 0.85, 0.9), shadow=False)
            ui.text("Enter 选中   Esc 关闭", px2 + 24, py2 + ph2 - 30, 12, (0.6, 0.68, 0.8, 0.9), shadow=False)
        if self.bus_ride is not None:
            ui.rect(0, 0, w, 46, (0.04, 0.05, 0.07, 0.9))
            ui.rect(0, h - 170, w, 170, (0.05, 0.06, 0.08, 0.94))
            ui.rect(0, h - 170, w, 8, (0.35, 0.45, 0.55, 0.8))
            ui.text("公交车 · 车内第一人称", w / 2, 14, 14, (0.9, 0.95, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.bus_ride['name']} · {int(self.bus_ride['left'] + 1)} 秒", w / 2, h - 150, 13,
                    (0.75, 0.88, 1.0, 0.95), align="center", shadow=False)
            for _sx in (w * 0.18, w * 0.82):
                ui.rect(_sx - 3, 46, 6, h - 216, (0.10, 0.12, 0.16, 0.9))
        if self.taxi_ride is not None:
            ui.rect(0, h - 150, w, 150, (0.03, 0.035, 0.05, 0.92))
            ui.rect(0, h - 150, w, 6, (0.2, 0.3, 0.45, 0.9))
            ui.text("出租车 · 第一人称", w / 2, h - 132, 14, (0.85, 0.9, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.taxi_ride['name']} · {int(self.taxi_ride['left'] + 1)} 秒", w / 2, h - 110, 13,
                    (0.7, 0.85, 1.0, 0.95), align="center", shadow=False)
            for sx in (40, w - 40):
                ui.rect(sx - 8, 120, 8, h - 280, (0.08, 0.1, 0.14, 0.9))
        if self.state == "worldmap":
            f = 1.18 if y_offset > 0 else 1 / 1.18
            self.map_zoom = max(0.4, min(12.0, self.map_zoom * f))

    def on_mouse_release_event(self, x, y, button):
        if self.search_active:
            if key == K.ESCAPE:
                self.search_active = False
                self.taxi_search = False
            elif key == K.BACKSPACE:
                self.search_text = self.search_text[:-1]
                self._search_update()
            elif key == K.ENTER:
                self._search_choose()
            return
        if self.search_active:
            pw2, ph2 = 560, 420
            px2, py2 = w / 2 - pw2 / 2, h / 2 - ph2 / 2
            ui.rect(0, 0, w, h, (0.01, 0.02, 0.04, 0.6))
            ui.panel(px2, py2, pw2, ph2, (0.03, 0.04, 0.06, 0.97), 14)
            ui.text("搜索地点（输入名称）", px2 + 24, py2 + 22, 20, (1.0, 0.92, 0.72, 1.0), bold=True, shadow=False)
            ui.rect(px2 + 24, py2 + 60, pw2 - 48, 44, (0.06, 0.08, 0.12, 1.0), 8)
            ui.text(self.search_text or "输入店名/站名/小区名…", px2 + 38, py2 + 72, 18,
                    (0.9, 0.95, 1.0, 1.0) if self.search_text else (0.45, 0.5, 0.58, 1.0), shadow=False)
            for i, poi in enumerate(self.search_results[:8]):
                yy = py2 + 120 + i * 32
                ui.text(poi.name, px2 + 30, yy, 15, (0.85, 0.9, 1.0, 1.0), shadow=False)
                ui.text(f"({poi.x:.0f}, {poi.z:.0f})", px2 + pw2 - 130, yy, 12, (0.6, 0.7, 0.85, 0.9), shadow=False)
            ui.text("Enter 选中   Esc 关闭", px2 + 24, py2 + ph2 - 30, 12, (0.6, 0.68, 0.8, 0.9), shadow=False)
        if self.bus_ride is not None:
            ui.rect(0, 0, w, 46, (0.04, 0.05, 0.07, 0.9))
            ui.rect(0, h - 170, w, 170, (0.05, 0.06, 0.08, 0.94))
            ui.rect(0, h - 170, w, 8, (0.35, 0.45, 0.55, 0.8))
            ui.text("公交车 · 车内第一人称", w / 2, 14, 14, (0.9, 0.95, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.bus_ride['name']} · {int(self.bus_ride['left'] + 1)} 秒", w / 2, h - 150, 13,
                    (0.75, 0.88, 1.0, 0.95), align="center", shadow=False)
            for _sx in (w * 0.18, w * 0.82):
                ui.rect(_sx - 3, 46, 6, h - 216, (0.10, 0.12, 0.16, 0.9))
        if self.taxi_ride is not None:
            ui.rect(0, h - 150, w, 150, (0.03, 0.035, 0.05, 0.92))
            ui.rect(0, h - 150, w, 6, (0.2, 0.3, 0.45, 0.9))
            ui.text("出租车 · 第一人称", w / 2, h - 132, 14, (0.85, 0.9, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.taxi_ride['name']} · {int(self.taxi_ride['left'] + 1)} 秒", w / 2, h - 110, 13,
                    (0.7, 0.85, 1.0, 0.95), align="center", shadow=False)
            for sx in (40, w - 40):
                ui.rect(sx - 8, 120, 8, h - 280, (0.08, 0.1, 0.14, 0.9))
        if self.state == "worldmap":
            self._map_drag = False

    def on_mouse_press_event(self, x, y, button):
        if self.search_active:
            if key == K.ESCAPE:
                self.search_active = False
                self.taxi_search = False
            elif key == K.BACKSPACE:
                self.search_text = self.search_text[:-1]
                self._search_update()
            elif key == K.ENTER:
                self._search_choose()
            return
        if self.search_active:
            pw2, ph2 = 560, 420
            px2, py2 = w / 2 - pw2 / 2, h / 2 - ph2 / 2
            ui.rect(0, 0, w, h, (0.01, 0.02, 0.04, 0.6))
            ui.panel(px2, py2, pw2, ph2, (0.03, 0.04, 0.06, 0.97), 14)
            ui.text("搜索地点（输入名称）", px2 + 24, py2 + 22, 20, (1.0, 0.92, 0.72, 1.0), bold=True, shadow=False)
            ui.rect(px2 + 24, py2 + 60, pw2 - 48, 44, (0.06, 0.08, 0.12, 1.0), 8)
            ui.text(self.search_text or "输入店名/站名/小区名…", px2 + 38, py2 + 72, 18,
                    (0.9, 0.95, 1.0, 1.0) if self.search_text else (0.45, 0.5, 0.58, 1.0), shadow=False)
            for i, poi in enumerate(self.search_results[:8]):
                yy = py2 + 120 + i * 32
                ui.text(poi.name, px2 + 30, yy, 15, (0.85, 0.9, 1.0, 1.0), shadow=False)
                ui.text(f"({poi.x:.0f}, {poi.z:.0f})", px2 + pw2 - 130, yy, 12, (0.6, 0.7, 0.85, 0.9), shadow=False)
            ui.text("Enter 选中   Esc 关闭", px2 + 24, py2 + ph2 - 30, 12, (0.6, 0.68, 0.8, 0.9), shadow=False)
        if self.bus_ride is not None:
            ui.rect(0, 0, w, 46, (0.04, 0.05, 0.07, 0.9))
            ui.rect(0, h - 170, w, 170, (0.05, 0.06, 0.08, 0.94))
            ui.rect(0, h - 170, w, 8, (0.35, 0.45, 0.55, 0.8))
            ui.text("公交车 · 车内第一人称", w / 2, 14, 14, (0.9, 0.95, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.bus_ride['name']} · {int(self.bus_ride['left'] + 1)} 秒", w / 2, h - 150, 13,
                    (0.75, 0.88, 1.0, 0.95), align="center", shadow=False)
            for _sx in (w * 0.18, w * 0.82):
                ui.rect(_sx - 3, 46, 6, h - 216, (0.10, 0.12, 0.16, 0.9))
        if self.taxi_ride is not None:
            ui.rect(0, h - 150, w, 150, (0.03, 0.035, 0.05, 0.92))
            ui.rect(0, h - 150, w, 6, (0.2, 0.3, 0.45, 0.9))
            ui.text("出租车 · 第一人称", w / 2, h - 132, 14, (0.85, 0.9, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.taxi_ride['name']} · {int(self.taxi_ride['left'] + 1)} 秒", w / 2, h - 110, 13,
                    (0.7, 0.85, 1.0, 0.95), align="center", shadow=False)
            for sx in (40, w - 40):
                ui.rect(sx - 8, 120, 8, h - 280, (0.08, 0.1, 0.14, 0.9))
        if self.state == "worldmap":
            if button == 1:
                self._map_drag = True
            return
        if self.screens.is_open():
            vx, vy = self._ui_mouse(x, y)
            idx = self.screens.click(vx, vy)
            if idx is not None:
                self._activate_screen()

    def on_resize(self, width, height):
        # Framebuffer size is synced every frame in _sync_size(); the callback
        # values are logical window sizes and would fight it on high-DPI screens.
        pass

    # ------------------------------------------------------------------ screens
    def _activate_screen(self):
        s = self.screens.screen
        if s is None:
            return
        item = s.current()
        if item is None:
            return
        self.screen_action(item.get("action", ""), item)

    def _close_screen(self):
        state = self.state
        if state == "title":
            # Esc on the title screen must not drop into a UI-less fly camera
            self.screens.open(ui.title_screen(self))
            return
        self.screens.close()
        # any gameplay screen/menu returns to a fully playable third-person state
        self.state = "play"
        self.playing = True
        try:
            self.tpcam.update(self.player, self.colliders_at(self.player.pos), 0.016)
            self._set_mouse(True)
        except Exception:
            pass

    def screen_action(self, action, item):
        if action == "start":
            self.screens.close()
            self.state = "play"
            self.playing = True
            self.player.money = self.money
            self.player.hp = self.hp
            self.player.hunger = self.hunger
            self._set_mouse(True)
        elif action == "resume":
            self.screens.close()
            self.state = "play"
            self._set_mouse(True)
        elif action == "quality":
            order = ["low", "medium", "high"]
            nxt = order[(order.index(self.preset) + 1) % 3]
            self.apply_preset(nxt)
            self.screens.open(ui.pause_screen(self) if self.state == "pause" else ui.title_screen(self))
        elif action == "dlc":
            self.screens.open(ui.dlc_screen(self))
            self.state = "dlc"
        elif action == "buy_dlc":
            self._buy_dlc(item["key"])
            self.screens.open(ui.dlc_screen(self))
        elif action == "help":
            self.help = True
            self.screens.close()
            self.state = "play"
        elif action == "save":
            self._write_save()
            self.screens.open(ui.pause_screen(self))
        elif action == "quit":
            self._write_save()
            self.wnd.close()
        elif action == "close":
            self._close_screen()
        elif action == "buy_goods":
            self._buy_good(item["good"])
            if self.interior is not None and getattr(self.interior, "kind", "") == "shop":
                self.screens.open(ui.shop_screen(self, self.interior.shop))
        elif action == "job_cashier":
            self._start_job("cashier")
            self.screens.close()
            self.state = "play"
        elif action == "work_promoter":
            self._start_job("promoter")
            self.screens.close()
            self.state = "play"
        elif action == "buy_house":
            self._buy_house()
            self.screens.open(ui.property_screen(self))
        elif action == "topup":
            self._refresh_balance()
            self.screens.open(ui.topup_screen(self))
            self.state = "topup"
        elif action == "topup_amount":
            self._open_topup(int(item.get("usd", 0)))
        elif action == "bus_ride":
            self._bus_ride(int(item.get("stop", 0)))
        elif action == "buy_vehicle":
            self._buy_vehicle(item["vehicle"])
        elif action == "phone_call":
            self.toast = "已拨打 110（示例通话）"
            self.toast_timer = 2.2
        elif action == "phone_jobs":
            self.screens.open(ui.job_screen(self, W.POI_BY_NAME.get("超市宣传员招募处·中央")))
            self.state = "job"
        elif action == "settings":
            self.screens.open(ui.settings_screen(self))
            self.state = "settings"
        elif action == "set_distance":
            _d = [50, 75, 100, 125, 150, 175, 200]
            _i = (_d.index(int(self.preset_radius)) + 1) % len(_d) if int(self.preset_radius) in _d else 0
            self.preset_radius = float(_d[_i])
            config.QUALITY[self.preset]["radius"] = float(_d[_i])
            self.apply_preset(self.preset)
            self.screens.open(ui.settings_screen(self))
        elif action == "set_fpscap":
            _c = [30, 45, 60, 75, 100, 125, 150, 175, 200]
            _i = (_c.index(self.fps_cap) + 1) % len(_c) if self.fps_cap in _c else 0
            self.fps_cap = _c[_i]
            self.screens.open(ui.settings_screen(self))
        elif action == "toggle_fullscreen":
            self._toggle_fullscreen()
            self.fullscreen = bool(getattr(self.wnd, "fullscreen", False))
            self.screens.open(ui.settings_screen(self))
        elif action == "cycle_quality":
            _order = ["low", "medium", "high"]
            _nxt = _order[(_order.index(self.preset) + 1) % 3]
            self.apply_preset(_nxt)
            self.preset_radius = config.QUALITY[_nxt]["radius"]
            self.screens.open(ui.settings_screen(self))
        elif action == "cycle_font":
            _f = ["微", "小", "默认", "大", "巨"]
            _sc = {"微": 0.8, "小": 0.9, "默认": 1.0, "大": 1.15, "巨": 1.3}
            self.font_size_label = _f[(_f.index(self.font_size_label) + 1) % len(_f)]
            self.ui.set_font_scale(_sc[self.font_size_label])
            self.screens.open(ui.settings_screen(self))
        elif action == "cycle_gui":
            _g = ["100%", "125%", "150%", "175%", "225%", "250%"]
            _sc = {"100%": 1.0, "125%": 1.25, "150%": 1.5, "175%": 1.75, "225%": 2.25, "250%": 2.5}
            self.gui_scale_label = _g[(_g.index(self.gui_scale_label) + 1) % len(_g)]
            self.ui.set_gui_scale(_sc[self.gui_scale_label])
            self.screens.open(ui.settings_screen(self))
        elif action == "cycle_engine":
            _e = ["OpenGL", "Pixel Art", "Render Dragon"]
            self.render_engine = _e[(_e.index(self.render_engine) + 1) % len(_e)]
            self._apply_render_engine()
            self.screens.open(ui.settings_screen(self))
        elif action == "cycle_aa":
            _a = ["自动", "1", "2", "3"]
            self.aa_mode = _a[(_a.index(self.aa_mode) + 1) % len(_a)]
            self._apply_render_engine()
            self.screens.open(ui.settings_screen(self))
        elif action == "phone_cities" or action == "travel_cities":
            self._city_screen()
        elif action == "travel_city":
            self.screens.open(ui.districts_screen(self, item["city"]))
            self.state = "districts"
        elif action == "travel_back":
            self._city_screen()
        elif action == "travel_district":
            self._travel_district(item["city"], item["district"], item["area"], item["dlc"])
        elif action == "phone_taxi":
            self.screens.open(ui.taxi_screen(self))
            self.state = "taxi"
        elif action == "taxi_search":
            self.screens.close()
            self.state = "play"
            self.taxi_search = True
            self.search_active = True
            self.search_text = ""
            self.search_results = []
        elif action == "taxi_start_selected":
            if self.taxi_dest is not None:
                self._start_taxi(self.taxi_dest)
        elif action == "taxi_start":
            self._start_taxi(item["poi"])
        elif action == "phone_resort":
            self.screens.open(ui.resort_screen(self))
            self.state = "resort"
        elif action == "buy_resort_ticket":
            if "arica-kingdom-dlc-resort-island" not in self.owned_dlc:
                self.toast = "需要先购买度假岛 DLC"
                self.toast_timer = 2.4
            elif self.player.money >= 30.0:
                self.player.money -= 30.0
                self.money = self.player.money
                self.resort_ticket = True
                self.toast = "门票购买成功 · 去 APRICTRA 码头登岛"
                self.toast_timer = 3.0
                self._write_save(silent=True)
            else:
                self.toast = "钱不够（门票 $30）"
                self.toast_timer = 1.8
        elif action == "book_resort_hotel":
            if self.player.money >= 75.0:
                self.player.money -= 75.0
                self.money = self.player.money
                self.resort_hotel_days += 1
                self.toast = f"酒店预订成功 · 共 {self.resort_hotel_days} 天"
                self.toast_timer = 2.8
                self._write_save(silent=True)
            else:
                self.toast = "钱不够（酒店 $75/天）"
                self.toast_timer = 1.8
        elif action == "resort_dlc":
            self.screens.open(ui.dlc_screen(self))
            self.state = "dlc"
        elif action == "phone_food":
            if not self.house_owned:
                self.toast = "需要先买房，外卖才能送到家"
                self.toast_timer = 2.4
            elif self.player.money >= 5.0:
                self.player.money -= 5.0
                self.money = self.player.money
                self.player.hunger = min(100.0, self.player.hunger + 30)
                self.hunger = self.player.hunger
                self.toast = "外卖送到家 · 饱食 +30（-$5.00）"
                self.toast_timer = 2.6
            else:
                self.toast = "钱不够"
                self.toast_timer = 1.6
        elif action == "phone_delivery":
            self._start_delivery()
        elif action == "buy_ticket":
            if self.player.money >= metro_mod.FARE:
                self.player.money -= metro_mod.FARE
                self.money = self.player.money
                self.ticket = True
                self.ticket_line = self.current_line
                self.toast = f"购票成功 · {self.current_line}号线 · 请通过闸机前往站台"
                self.toast_timer = 2.5
            else:
                self.toast = "余额不足"
                self.toast_timer = 1.6
            self._close_screen()
        elif action == "sell_bottles":
            n = self.inventory.bottle_count()
            if n > 0:
                earn = n * config.BOTTLE_SELL_PRICE
                self.player.money += earn
                self.money = self.player.money
                self.inventory.remove_bottles(n)
                self.toast = f"卖出空瓶子 ×{n} · 获得 ${earn:.2f}"
                self.toast_timer = 2.6
            self.screens.open(ui.recycle_screen(self))
        elif action == "metro_map":
            self.screens.open(ui.map_screen(self))

    def _buy_good(self, good):
        name, price, hunger, kind = good
        p = self.player
        if p.money < price:
            self.toast = "钱不够"
            self.toast_timer = 1.5
            return
        if kind == "phone":
            p.money -= price
            self.money = p.money
            self.phone_owned = True
            self.inventory.add("手机", "phone", 0.0, 1)
            self.toast = "买下手机 · 按 1-9 选中后使用打开 App"
            self.toast_timer = 2.8
            return
        if kind == "speed":
            p.money -= price
            self.money = p.money
            p.speed_run = min(8.0, p.speed_run + 0.4)
            self.toast = f"穿上了{name} · 奔跑更快了"
            self.toast_timer = 2.0
            return
        if kind == "service":
            p.money -= price
            self.money = p.money
            self.toast = f"{name} 完成"
            self.toast_timer = 2.0
            return
        effect = hunger if kind in ("food", "drink") else (40 if kind == "heal40" else 15)
        n = self.inventory.add(name, kind, effect)
        if n == 0:
            self.toast = "物品栏已满 · 先按 1-9 用掉一些"
            self.toast_timer = 2.4
            return
        p.money -= price
        self.money = p.money
        if kind in ("food", "drink", "heal40", "heal15"):
            self.toast = f"已放入物品栏：{name} ×{n}（按数字键使用）"
        else:
            self.toast = f"买下了 {name} ×{n}"
        self.toast_timer = 2.4

    def _buy_house(self):
        if self.house_owned:
            return
        if self.player.money >= config.HOUSE_PRICE:
            self.player.money -= config.HOUSE_PRICE
            self.money = self.player.money
            self.house_owned = True
            self.house_name = self.property_target
            self._write_save(silent=True)
            self.toast = "买下了东河小区的一居室 · 可以回家睡觉存档了"
            self.toast_timer = 3.0
        else:
            self.toast = "钱不够 · 需要 $100"
            self.toast_timer = 2.0

    def _start_job(self, kind):
        if kind == "cashier":
            self.job = {"kind": "cashier", "left": config.CASHIER_MINUTES * 60.0,
                        "total": config.CASHIER_MINUTES * 60.0, "pay": config.CASHIER_PAY,
                        "name": "收银员"}
        else:
            self.job = {"kind": "promoter", "left": config.PROMOTER_MINUTES * 60.0,
                        "total": config.PROMOTER_MINUTES * 60.0, "pay": config.PROMOTER_PAY,
                        "name": "超市宣传员"}
        self.toast = f"开始工作：{self.job['name']} · 每 {int(self.job['total'] // 60)} 分钟 ${self.job['pay']:.0f}"
        self.toast_timer = 3.0

    def _finish_job(self):
        if not self.job:
            return
        frac = 1.0 - max(0.0, self.job["left"]) / self.job["total"]
        pay = round(self.job["pay"] * frac, 2)
        self.player.money += pay
        self.money = self.player.money
        self.toast = f"工作结束 · 获得 ${pay:.2f}"
        self.toast_timer = 3.0
        self.job = None
        self._write_save(silent=True)

    def _bus_ride(self, idx):
        try:
            name, bx, bz = W.BUS_STOPS[idx]
        except Exception:
            return
        p = self.player
        if p.money < 1.0:
            self.toast = "公交票价 $1.00，钱不够"
            self.toast_timer = 1.8
            return
        p.money -= 1.0
        self.money = p.money
        dest = (W.W(bx), W.W(bz))
        dist = math.hypot(dest[0] - p.pos[0], dest[1] - p.pos[2])
        secs = max(3.0, min(30.0, dist / 45.0))
        self.bus_ride = {"name": name, "pos": dest, "left": secs, "total": secs,
                         "from": (p.pos[0], p.pos[2])}
        self.screens.close()
        self.state = "play"
        self.toast = f"已上车 · 前往 {name}（约 {int(secs)} 秒）"
        self.toast_timer = 3.0
        self._write_save(silent=True)

    def _texas_code(self):
        try:
            import tkinter as tk
            from tkinter import simpledialog
            root = tk.Tk(); root.withdraw()
            code = simpledialog.askstring("兑换码", "输入德克萨斯市兑换码：", parent=root)
            root.destroy()
        except Exception:
            code = None
        _codes = {"CHARGOCCTVOBE", "CHARGOGGAGOGGMANCHAUGGAGOGGCHAUBUNAGUNGAMAUGG"}
        if code and code.strip().upper() in _codes:
            self.owned_dlc.add("arica-kingdom-dlc-texas")
            self._write_save(silent=True)
            self.toast = "兑换成功：德克萨斯市已解锁"
        else:
            self.toast = "兑换码无效"
        self.toast_timer = 3.0

    def _travel_district(self, city_key, name, area, dlc):
        from . import cities as C
        city = C.CITIES[city_key]
        if dlc == "coming":
            self.toast = f"{city['name']}·{name} 即将推出"
            self.toast_timer = 2.6
            return
        if dlc and dlc not in self.owned_dlc and not self.grant_all:
            self.toast = f"{name} 是 DLC 区域 · 请先购买"
            self.toast_timer = 3.0
            self.screens.open(ui.dlc_screen(self))
            self.state = "dlc"
            return
        rural = area < 120 and ("拉尔斯特" in name or area < 80)
        self.checkpoint_pass = False
        self._saved_at = ""
        self._cloud_push_at = 0.0
        self._cloud_busy = False
        self._cloud_inbox = None
        self.render_engine = "OpenGL"
        self.aa_mode = "自动"
        self._save_return()
        self.screens.close()
        from . import cities as _C
        _counts = _C.district_counts(area)
        self._enter_room(interiors.build_district(self.gfx, f"{city_key}:{name}",
                         f"{city['name']}·{name}", area, rural, _counts),
                         f"{city['name']} · {name} · {area} km²")
        self.state = "play"
        _pc = getattr(self.interior, "poi_counts", {})
        self.toast = (f"已到达 {city['name']}·{name}（{area} km²）· 小区 {_pc.get('neighborhood', 0)} / "
                      f"学校 {_pc.get('school', 0)} / 商店 {_pc.get('shop', 0)} / 回收点 {_pc.get('recycle', 0)}")
        self.toast_timer = 3.4

    def _apply_render_engine(self):
        base = float(config.QUALITY[self.preset]["render_scale"])
        if self.render_engine == "Pixel Art":
            self.gfx.set_render_scale(0.22)
            self.gfx.set_pixelated(True)
            self.toast = "Pixel Art：低分辨率马赛克渲染，帧率大幅提升"
        elif self.render_engine == "Render Dragon":
            self.gfx.set_render_scale(base)
            self.toast = "Render Dragon 即将推出，已回退 OpenGL"
        else:
            self.gfx.set_pixelated(False)
            _mult = {"自动": 1.0, "1": 1.25, "2": 1.5, "3": 2.0}.get(self.aa_mode, 1.0)
            self.gfx.set_render_scale(min(2.0, base * _mult))
            self.toast = f"OpenGL · 抗锯齿 {self.aa_mode}"
        self.toast_timer = 2.6

    def _city_screen(self):
        if not self.checkpoint_pass and not self.grant_all:
            self.toast = "请先到公安检查站缴纳 $1 通行费"
            self.toast_timer = 3.0
            return
        self.screens.open(ui.cities_screen(self))
        self.state = "cities"

    def _enter_district(self, poi):
        key = poi.data.get("district", "")
        dlc = "arica-kingdom-dlc-district-" + key
        if dlc not in self.owned_dlc and not self.grant_all:
            self.toast = "该地区是 DLC 内容 · 购买后才能进入"
            self.toast_timer = 3.0
            self.screens.open(ui.dlc_screen(self))
            self.state = "dlc"
            return
        meta = {
            "sanzhe": ("伊吾市叁哲区", 127, False),
            "yute": ("伊吾市雨特区", 138, False),
            "larst-upper": ("伊吾市拉尔斯特上旗", 33, True),
            "larst-lower": ("伊吾市拉尔斯特下旗", 25, True),
        }.get(key, ("伊吾市扩展区", 100, False))
        self._save_return()
        self._enter_room(interiors.build_district(self.gfx, key, meta[0], meta[1], meta[2]),
                         f"{meta[0]} · {meta[1]} km²")
        self.toast = f"已进入 {meta[0]}（{meta[1]} km²）"
        self.toast_timer = 3.0

    def _enter_plaza(self):
        self._save_return()
        self._enter_room(interiors.build_plaza_mall(self.gfx), "查尔特广场 · 商场")
        self.toast = "查尔特广场 · 8 家店 / 扶梯 / 电梯 / 停车场 / 楼梯间"
        self.toast_timer = 3.2

    def _enter_resort(self):
        if "arica-kingdom-dlc-resort-island" not in self.owned_dlc and not self.grant_all:
            self.toast = "度假岛是 DLC 内容 · 购买后才能在手机 APP 购票登岛"
            self.toast_timer = 3.2
            self.screens.open(ui.dlc_screen(self))
            self.state = "dlc"
            return
        if not self.resort_ticket:
            self.toast = "请先在手机「APRICTRA度假岛」APP 购买门票（$30）"
            self.toast_timer = 3.2
            return
        self.resort_ticket = False
        self._save_return()
        self.resort_inside = True
        self._enter_room(interiors.build_resort(self.gfx), "APRICTRA 度假岛")
        self.toast = "已登岛 · 沙滩、50 家酒店、泳池随便逛"
        self.toast_timer = 3.2

    def _buy_vehicle(self, veh):
        p = self.player
        if p.money < veh["price"]:
            self.toast = "钱不够"
            self.toast_timer = 1.6
            return
        p.money -= veh["price"]
        self.money = p.money
        self.vehicle = dict(veh)
        self.riding = True
        _cols = self.colliders_at(p.pos)
        _sx, _sz = self._safe_arrival(p.pos[0], p.pos[2], _cols, radius=0.6)
        p.pos[0], p.pos[2] = _sx, _sz
        p.vehicle_speed = veh["speed"]
        self.toast = f"买下 {veh['name']} · 按 V 上/下车"
        self.toast_timer = 3.0
        self._write_save(silent=True)

    def _refresh_balance(self):
        if not self.vtx_token or self._balance_running:
            return
        token = self.vtx_token
        self._balance_running = True

        def run():
            try:
                from . import vtx_sdk
                api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
                api.set_token(token)
                me = api.me()
                acc = me.get("account") or {}
                self._balance_result = float(acc.get("money", 0) or 0)
            except Exception as exc:
                print("balance error", exc)
            self._balance_running = False

        import threading
        threading.Thread(target=run, daemon=True).start()

    def _start_guest(self):
        self.guest = True
        self.account = None
        self.account_name = "游客"
        self.state = "play"
        self.playing = True
        self.screens.close()
        self.player.money = self.money
        self.player.hp = self.hp
        self.player.hunger = self.hunger
        self._set_mouse(True)
        self.toast = "游客模式：不能充值、不能买 DLC、不能保存"
        self.toast_timer = 4.0

    def _open_topup(self, usd):
        if getattr(self, "guest", False):
            self.toast = "游客模式不能充值"
            self.toast_timer = 2.4
            return
        # direct in-game password login (no cross-language messaging)
        user = None
        pw = None
        try:
            import tkinter as tk
            from tkinter import simpledialog
            root = tk.Tk()
            root.withdraw()
            user = simpledialog.askstring("VTX 账户", "请输入 VTX 登录名：", parent=root,
                                          initialvalue=self.account or "")
            pw = simpledialog.askstring("VTX 账户", "请输入密码：", show="•", parent=root) if user else None
            root.destroy()
            if user and pw:
                from . import vtx_sdk
                api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
                data = api.login(user, pw)
                self.vtx_token = data.get("token", "") or ""
                self.account = user
                self.account_name = (data.get("account") or {}).get("username") or user
                self._refresh_balance()
        except Exception as exc:
            print("topup login skipped", exc)
        vtx = usd * 0.05
        if not user or not pw or not self.vtx_token:
            self.toast = "需要先登录 VTX 账户才能充值"
            self.toast_timer = 2.6
            return
        try:
            from . import vtx_sdk
            api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
            api.set_token(self.vtx_token)
            api.pay(f"{vtx:.2f}", "XRing", f"Arica Kingdom 充值 ${usd:.2f} 游戏币",
                    name=user[:20], password=pw)
            self.player.money = float(self.player.money) + usd
            self.money = self.player.money
            self._write_save(silent=True)
            self.toast = f"充值成功：游戏币 +${usd:.2f}（消耗 {vtx:.2f} VTX）"
        except Exception as exc:
            self.toast = f"充值失败：{exc}"
        self.toast_timer = 4.0
        self._refresh_balance()

    def _start_delivery(self):
        if self.job:
            self.toast = "已有工作进行中"
            self.toast_timer = 1.8
            return
        self.job = {"kind": "delivery", "left": 120.0, "total": 120.0, "pay": 6.0, "name": "外卖配送"}
        self.screens.close()
        self.state = "play"
        self.toast = "接单成功 · 2 分钟后送达，报酬 $6.00"
        self.toast_timer = 2.8

    def _buy_dlc(self, key):
        if getattr(self, "guest", False):
            self.toast = "游客模式不能购买 DLC"
            self.toast_timer = 2.4
            return
        info = config.DLC.get(key)
        if info is None or key in self.owned_dlc:
            return
        if self.grant_all:
            self._grant_dlc(key)
            return
        paid = self._vtx_pay(info["price"], f"Arica Kingdom DLC: {info['name']}")
        if paid:
            self._grant_dlc(key)
        else:
            self.toast = "未完成购买（需要 VTX 账户）"
            self.toast_timer = 3.0

    def _sync_dlc_cloud(self):
        if not self.vtx_token:
            return
        token = self.vtx_token
        payload = sorted(self.owned_dlc)

        def run():
            try:
                from . import vtx_sdk
                api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
                api.set_token(token)
                api.set_data("arica-kingdom", {"dlc": payload})
            except Exception:
                pass

        try:
            import threading
            threading.Thread(target=run, daemon=True).start()
        except Exception:
            pass

    def _grant_dlc(self, key):
        keys = [key]
        bundle = config.DLC.get(key, {}).get("bundle")
        if bundle:
            keys.extend(bundle)
        self.owned_dlc.update(keys)
        self._save_entitlements()
        self._sync_dlc_cloud()
        self.apply_preset(self.preset)
        self.toast = f"已解锁：{config.DLC[key]['name']}"
        self.toast_timer = 3.0

    def _vtx_pay(self, price, desc):
        try:
            import tkinter as tk
            from tkinter import simpledialog, messagebox
        except Exception:
            return False
        try:
            import vtx_sdk
            VTX = vtx_sdk.VTX
        except Exception:
            try:
                from . import vtx_sdk
                VTX = vtx_sdk.VTX
            except Exception:
                return False
        root = tk.Tk()
        root.withdraw()
        user = simpledialog.askstring("VTX 账户", f"购买「{desc}」需要 {price} VTX\n请输入 VTX 登录名：", parent=root)
        if not user:
            root.destroy()
            return False
        pw = simpledialog.askstring("VTX 账户", "请输入密码：", show="•", parent=root)
        if not pw:
            root.destroy()
            return False
        try:
            api = VTX("https://xsmmc.caldson.us.ci")
            api.login(user, pw)
            self.vtx_token = api.token or ""
            api.pay(price, "Arica Kingdom", desc, name=(user or "player")[:20], password=pw)
            root.destroy()
            return True
        except Exception as e:
            messagebox.showerror("购买失败", str(e))
            root.destroy()
            return False

    # ------------------------------------------------------------------ world
    def _debug_enter(self, what):
        self.playing = True
        self.state = "play"
        if what == "shop":
            poi = next(p for p in W.POIS if p.kind == "shop")
            self._enter_shop(poi)
        elif what == "metro":
            poi = next(p for p in W.POIS if p.kind == "metro_entrance")
            self._enter_station(poi)
        elif what == "home":
            self._enter_home()
        elif what == "platform":
            self._save_return()
            self._enter_room(interiors.build_platform(self.gfx, "三奇站"), "三奇站 · 站台")
        elif what == "train":
            self._save_return()
            self._enter_room(interiors.build_train(self.gfx), "列车")
            self.mode = "train"
            self.train_ride = {"dest": "伊甸路站", "left": 26.0, "from": "三奇站", "mins": 3}
        self._set_mouse(True)

    def _debug_screen(self, name):
        if name == "shop":
            shop = W.SHOPS[0]
            self.interior = interiors.build_shop_scene(self.gfx, shop)
            self.mode = "interior"
            self.screens.open(ui.shop_screen(self, shop))
        elif name == "dlc":
            self.screens.open(ui.dlc_screen(self))
        elif name == "pause":
            self.screens.open(ui.pause_screen(self))
        elif name == "title":
            self.screens.open(ui.title_screen(self))
        elif name == "ticket":
            self.screens.open(ui.ticket_screen(self))
        elif name == "property":
            self.screens.open(ui.property_screen(self))
        elif name == "map":
            self.screens.open(ui.map_screen(self))
        elif name == "recycle":
            self.screens.open(ui.recycle_screen(self))
        elif name == "vehicle":
            self.screens.open(ui.vehicle_screen(self))
        elif name == "topup":
            self.screens.open(ui.topup_screen(self))
        elif name == "phone":
            self.screens.open(ui.phone_screen(self))

    def _build_interact_points(self):
        """Street-level interaction anchors: doors, gates, kiosks (world metres)."""
        pts = []
        for poi in W.POIS:
            x, z = W.W(poi.x), W.W(poi.z)
            kind = poi.kind
            radius = 4.0
            if kind == "shop":
                shop = poi.data.get("shop")
                d = W.W(shop.d) if shop else W.W(poi.d)
                z = z - d * 0.5 - 2.2
                radius = 4.2
            elif kind == "metro_entrance":
                radius = 6.0
            elif kind == "bike":
                radius = 6.0
            elif kind == "compound":
                z = z - W.W(poi.d) * 0.5 - 2.0
                radius = 7.0
            elif kind == "resort_dock":
                z = z - W.W(poi.d) * 0.5 - 3.0
                radius = 9.0
            elif kind == "district_gate":
                z = z - W.W(poi.d) * 0.5 - 2.0
                radius = 9.0
            elif kind == "bus_stop":
                z = z - W.W(poi.d) * 0.5 - 1.6
                radius = 6.0
            elif kind == "vehicle":
                z = z - W.W(poi.d) * 0.5 - 2.4
                radius = 6.0
            elif kind == "office":
                z = z - W.W(poi.d) * 0.5 - 2.4
                radius = 6.0
            elif kind == "recruitment":
                radius = 3.8
            elif kind == "construction":
                z = z - W.W(poi.d) * 0.5 - 2.4
                radius = 6.0
            elif kind == "recycle":
                radius = 6.5
            elif kind in ("park", "plaza", "scenic", "university", "school"):
                radius = max(12.0, min(45.0, max(W.W(poi.w), W.W(poi.d)) * 0.35))
            pts.append((x, z, radius, poi))
        return pts

    def colliders_at(self, pos, radius=42.0):
        out = []
        if self.mode == "interior" and self.interior is not None:
            return self.interior.colliders
        px, pz = pos[0], pos[2]
        for chunk in self.chunks.values():
            if abs(chunk.cx - px) > radius + 32 or abs(chunk.cz - pz) > radius + 32:
                continue
            out.extend(chunk.colliders)
        for lm in self.visible_landmarks:
            out.extend(lm.get("colliders", ()))
        return out

    def stream_city(self, px, pz):
        radius = self.detail_radius + 64.0
        cx0 = int(math.floor((px - radius) / 64.0))
        cx1 = int(math.floor((px + radius) / 64.0))
        cz0 = int(math.floor((pz - radius) / 64.0))
        cz1 = int(math.floor((pz + radius) / 64.0))
        built = 0
        for cx in range(cx0, cx1 + 1):
            for cz in range(cz0, cz1 + 1):
                key = (cx, cz)
                if key in self.chunks:
                    continue
                if built >= 8:
                    break
                self.chunks[key] = self.city.build_chunk(cx, cz)
                built += 1
        if built:
            return
        if len(self.chunks) > 520:
            for key in list(self.chunks.keys()):
                c = self.chunks[key]
                if math.dist((c.center[0], c.center[2]), (px, pz)) > self.view_radius + 400:
                    self.city.release_chunk(c)
                    del self.chunks[key]

    def cull(self, px, pz):
        vis = []
        for chunk in self.chunks.values():
            d = math.hypot(chunk.center[0] - px, chunk.center[2] - pz)
            if d > self.view_radius + 48:
                continue
            if not sphere_in_frustum(self.camera.planes, chunk.center, 52.0):
                continue
            vis.append(chunk)
        self.visible_chunks = vis
        lms = []
        for lm in self.city.landmarks:
            d = math.hypot(lm["x"] - px, lm["z"] - pz)
            if d > self.view_radius + lm["radius"] * 0.25:
                continue
            if not sphere_in_frustum(self.camera.planes, np.array([lm["x"], 8.0, lm["z"]], F32), lm["radius"]):
                continue
            self.city._ensure_landmark(lm)
            lms.append(lm)
        self.visible_landmarks = lms

    def update_sky(self, dt):
        hour = self.forced_hour if self.forced_hour is not None else self.clock.hour
        wea = self.weather.current()
        if self.forced_weather:
            wea.kind = self.forced_weather
            labels = {"clear": "晴", "rain": "雨", "cloudy": "多云", "fog": "雾",
                      "snow": "雪", "thunder": "雷雨", "overcast": "阴", "sunset": "晴"}
            wea.label = labels.get(self.forced_weather, "晴")
            clouds = {"clear": 0.1, "rain": 0.9, "cloudy": 0.6, "fog": 0.8,
                      "snow": 0.8, "thunder": 1.0, "overcast": 0.9, "sunset": 0.3}
            wea.cloud = clouds.get(self.forced_weather, 0.2)
            wea.wet = 0.9 if self.forced_weather in ("rain", "thunder") else 0.0
            wea.rain = 1.0 if self.forced_weather in ("rain", "thunder") else 0.0
            wea.fog_boost = 0.02 if self.forced_weather == "fog" else 0.0
        st = systems.sky_state(hour, wea)
        g = self.gfx
        g.sun_dir = st["sun_dir"]
        g.sun_color = st["sun_color"]
        g.sky_ambient = st["sky_ambient"]
        g.ground_ambient = st["ground_ambient"]
        g.fog_color = st["fog_color"]
        g.night = st["night"]
        g.zenith = st["zenith"]
        g.horizon = st["horizon"]
        g.sunset_amount = st["sunset_amount"]
        g.cloud = st["cloud"]
        g.wet = st["wet"]
        g.fog_density = config.QUALITY[self.preset]["fog_density"] + st["fog_boost"]
        self.exposure = st["exposure"]
        if self.mode != "city":
            g.sun_color = st["sun_color"] * 0.22
            g.sky_ambient = np.array([0.62, 0.60, 0.56], F32)
            g.ground_ambient = np.array([0.34, 0.32, 0.30], F32)
            g.fog_color = np.array([0.03, 0.033, 0.042], F32)
            g.fog_density = 0.010
            g.night = 0.3
            self.exposure = 1.05
        self.sky = st
        self.weather_now = wea

    # ------------------------------------------------------------------ play
    def update_fly(self, dt):
        K = self.wnd.keys
        speed = 26.0 * (4.0 if K.LEFT_SHIFT in self.keys else 1.0)
        fwd = np.array([math.sin(self.yaw) * math.cos(self.pitch), math.sin(self.pitch),
                        math.cos(self.yaw) * math.cos(self.pitch)], F32)
        right = normalize(np.cross(fwd, np.array([0, 1, 0], F32)))
        move = np.zeros(3, F32)
        if K.W in self.keys:
            move += fwd
        if K.S in self.keys:
            move -= fwd
        if K.D in self.keys:
            move += right
        if K.A in self.keys:
            move -= right
        if K.SPACE in self.keys:
            move[1] += 1
        if K.LEFT_CTRL in self.keys:
            move[1] -= 1
        if np.linalg.norm(move) > 0:
            self.fly_pos += normalize(move) * speed * dt

    def _search_update(self):
        q = self.search_text.strip().lower()
        if not q:
            self.search_results = []
            return
        self.search_results = [p for p in W.POIS if q in p.name.lower()][:12]

    def _search_choose(self):
        if not self.search_results:
            return
        poi = self.search_results[0]
        self.taxi_dest = poi
        self.search_active = False
        if getattr(self, "taxi_search", False):
            self.taxi_search = False
            self._start_taxi(poi)
            return
        self.toast = f"已选：{poi.name}（地图坐标 {poi.x:.0f}, {poi.z:.0f}）"
        self.toast_timer = 3.0

    @staticmethod
    def _safe_arrival(x, z, colliders, radius=0.4):
        def free(px, pz):
            for (cx, cz, cw, cd, ch) in colliders:
                if abs(px - cx) < cw * 0.5 + radius and abs(pz - cz) < cd * 0.5 + radius:
                    return False
            return True
        if free(x, z):
            return x, z
        for ring in range(3, 46, 2):
            for k in range(16):
                ang = k * math.pi / 8.0
                px, pz = x + math.cos(ang) * ring, z + math.sin(ang) * ring
                if free(px, pz):
                    return px, pz
        return x, z

    def _start_taxi(self, poi):
        p = self.player
        dest = (W.W(poi.x), W.W(poi.z))
        dist = math.hypot(dest[0] - p.pos[0], dest[1] - p.pos[2])
        cost = round(2.0 + dist * 0.01, 2)
        if p.money < cost:
            self.toast = f"打车需要 ${cost:.2f}，钱不够"
            self.toast_timer = 2.0
            return
        p.money -= cost
        self.money = p.money
        self.taxi_ride = {"from": (p.pos[0], p.pos[2]), "to": dest, "left": max(3.0, min(30.0, dist / 14.0)),
                          "total": max(3.0, min(30.0, dist / 14.0)), "name": poi.name, "cost": cost}
        self.screens.close()
        self.state = "play"
        self.toast = f"已上车 · 前往 {poi.name}（${cost:.2f}）"
        self.toast_timer = 2.6

    def update_play(self, dt):
        if CLI.get("speed_test"):
            if self._st_start is None:
                self.vehicle = {"name": "speed-test", "speed": 10.0, "price": 0.0}
                self.riding = True
                self.player.vehicle_speed = 10.0
                _r = W.ROADS[0]
                self.player.pos[0] = W.W(_r.a) + 30.0
                self.player.pos[1] = 0.0
                self.player.pos[2] = W.W(_r.coord)
                self.player.cam_yaw = math.pi / 2.0
                self._st_start = (self.player.pos[0], self.player.pos[2], time.time())
                self.keys.add(self.wnd.keys.W)
            elif time.time() - self._st_start[2] >= 2.0:
                import math as _m
                dx = self.player.pos[0] - self._st_start[0]
                dz = self.player.pos[2] - self._st_start[1]
                print("SPEEDTEST", round(_m.hypot(dx, dz) / 2.0, 2), "m/s dx", round(dx, 2), "dz", round(dz, 2))
                self._st_start = None
                self.wnd.close()
        p = self.player
        if self._balance_result is not None:
            self.vtx_balance = self._balance_result
            self._balance_result = None
            if self.state == "topup":
                self.screens.open(ui.topup_screen(self))
            pend = self._topup_pending
            if pend is not None and pend["before"] is None:
                pend["before"] = self.vtx_balance
                pend = None
            if pend is not None:
                before = pend["before"]
                if self.vtx_balance >= before + pend["vtx"] * 0.98:
                    self.toast = f"充值到账 +{pend['vtx']:.2f} VTX · 当前 {self.vtx_balance:.2f} VTX"
                    self.toast_timer = 3.5
                    self._topup_pending = None
        pend = self._topup_pending
        if pend is not None:
            now = time.time()
            if now > pend["at"] + 180:
                self.toast = "未检测到充值到账，请确认已在充值页完成支付"
                self.toast_timer = 4.0
                self._topup_pending = None
            elif now >= self._topup_checked:
                self._topup_checked = now + 3.0
                self._refresh_balance()
        if CLI.get("title_esc_test"):
            if self.frames == 5:
                self.state = "title"
                self.screens.open(ui.title_screen(self))
            elif self.frames == 9:
                print("TESC before state", self.state, "screen", self.screens.is_open())
                self._on_press(self.wnd.keys.ESCAPE)
                print("TESC after state", self.state, "screen", self.screens.is_open(),
                      "playing", self.playing)
        if CLI.get("close_test"):
            if self.frames == 5:
                self.screens.open(ui.topup_screen(self))
                self.state = "topup"
            elif self.frames == 9:
                print("CLOSE before state", self.state, "playing", self.playing)
                self._on_press(self.wnd.keys.ESCAPE)
                print("CLOSE after state", self.state, "playing", self.playing,
                      "screen", self.screens.is_open())
        if CLI.get("taxi_test") and self.frames == 4:
            _poi = sorted(W.POIS, key=lambda q: (W.W(q.x) - p.pos[0]) ** 2 + (W.W(q.z) - p.pos[2]) ** 2)[2]
            self._start_taxi(_poi)
        if CLI.get("bus_test"):
            if self.frames == 5:
                self._bus_ride(1)
                if self.bus_ride:
                    self.bus_ride["left"] = 0.05
                print("BUSTEST start", self.bus_ride)
            elif self.frames == 12 and not self.bus_ride:
                print("BUSTEST arrived pos", self.player.map_pos)
        if CLI.get("ride_test"):
            if self.frames == 4:
                self.current_line = 1
                self.current_station = "三奇站"
                self.ticket = True
                self.ticket_line = 1
                self.metro.trains[(1, "三奇站")] = metro_mod.Train("三奇站", 1, 1)
                self._enter_platform()
            elif self.frames == 8 and getattr(self.interior, "kind", "") == "platform":
                self._try_board()
                if self.train_ride:
                    self.train_ride["left"] = 0.01
                print("RIDE board mode", self.mode, self.train_ride)
            elif self.frames == 16 and self.train_ride:
                print("RIDE arrive", self.train_ride)
                self._on_press(self.wnd.keys.E)
                print("RIDE alight mode", self.mode, getattr(self.interior, "kind", None),
                      self.current_station)

        if CLI.get("exit_test") and self.frames == 5:
            self.current_station = "伊甸路站"
            self.ticket = False
            self._enter_room(interiors.build_platform(self.gfx, "伊甸路站"), "伊甸路站 · 站台")
            self.player.pos = np.array([0.0, 0.0, 7.0], F32)
        if CLI.get("exit_test") and self.frames == 9:
            print("XIT prompt=%r near=%r mode=%s kind=%s" % (
                self.prompt, (self.nearby_interior or {}).get("action"), self.mode,
                getattr(self.interior, "kind", None)))
            self._on_press(self.wnd.keys.E)
            print("XIT after mode=%s kind=%s title=%s" % (
                self.mode, getattr(self.interior, "kind", None), getattr(self, "interior_title", None)))
        if CLI.get("e_test") and self.frames == 8:
            print("ETEST before prompt=%r nearby=%r mode=%s" % (
                self.prompt, (self.nearby_interior or {}).get("action"), self.mode))
            self._on_press(self.wnd.keys.E)
            print("ETEST after mode=%s kind=%s" % (self.mode, getattr(self.interior, "kind", None)))
        if CLI.get("metro_flow"):
            if self.frames == 4 and getattr(self.interior, "kind", "") == "station":
                self.ticket = True
                self.player.pos = np.array([-13.0, 0.0, 3.6], F32)
                print("MFLOW hall ticket", self.ticket)
            elif self.frames == 8 and getattr(self.interior, "kind", "") == "station":
                print("MFLOW near", (self.nearby_interior or {}).get("action"), self.prompt)
                self.interact()
                print("MFLOW after interact kind", getattr(self.interior, "kind", None))
            elif self.frames == 14 and getattr(self.interior, "kind", "") == "platform":
                st = self.current_station or "三奇站"
                self.metro.trains[(self.current_line, st)] = metro_mod.Train(st, self.current_line)
                self.player.pos = np.array([0.0, 0.0, 1.0], F32)
                print("MFLOW platform train", self.metro.train_at(st, self.current_line) is not None)
            elif self.frames == 18 and getattr(self.interior, "kind", "") == "platform":
                print("MFLOW prompt", self.prompt)
                self.interact()
                print("MFLOW board mode", self.mode, "ride", self.train_ride)
        if CLI.get("sprint_test"):
            if self.frames == 6:
                self.keys.add(self.wnd.keys.W)
                self.keys.add(getattr(self.wnd.keys, "LEFT_CTRL", self.wnd.keys.LEFT_SHIFT))
                self._sprint_probe = {"start": p.pos.copy(), "frame": 6}
            elif getattr(self, "_sprint_probe", {}).get("start") is not None and self.frames == 66:
                d = math.hypot(p.pos[0] - self._sprint_probe["start"][0],
                               p.pos[2] - self._sprint_probe["start"][2])
                print("SPRINTTEST distance %.2f m in %d frames" % (d, 60))
        K = self.wnd.keys
        w_held = K.W in self.keys
        fwd = (1.0 if w_held else 0.0) - (1.0 if K.S in self.keys else 0.0)
        strafe = (1.0 if K.D in self.keys else 0.0) - (1.0 if K.A in self.keys else 0.0)
        if not w_held:
            self.sprint_tap = False
        ctrl = any(getattr(K, n, None) in self.keys for n in ("LEFT_CTRL", "RIGHT_CTRL"))
        sprint = bool(self.sprint_tap or ctrl or (K.LEFT_SHIFT in self.keys))
        self.sprinting = sprint and w_held
        jump = K.SPACE in self.keys
        colliders = self.colliders_at(p.pos)
        if self.state == "play" and not self.screens.is_open():
            if self.vehicle and getattr(self, "riding", False):
                try:
                    self.player.vehicle_speed = float(self.vehicle.get("speed", 1.0))
                except Exception:
                    self.player.vehicle_speed = 1.0
            elif self.taxi_ride is None and not self.bus_ride:
                self.player.vehicle_speed = 0.0
            if self.mode != "train" and self.taxi_ride is None:
                _before = (p.pos[0], p.pos[2])
                move_player(p, dt, fwd, strafe, sprint, jump, colliders)
                if self.vehicle and getattr(self, "riding", False):
                    _d = math.hypot(p.pos[0] - _before[0], p.pos[2] - _before[1])
                    self._probe_d += _d
                    self._probe_t += dt
                    if self._probe_t >= 1.0:
                        self._probe_ms = self._probe_d / self._probe_t
                        self._probe_d = 0.0
                        self._probe_t = 0.0
                    self.vehicle_battery = max(0.0, self.vehicle_battery - _d * 0.002)
                    if self.vehicle_battery <= 0.0:
                        self.riding = False
                        p.vehicle_speed = 0.0
                        self.toast = "电动车没电了 · 请到充电站充电"
                        self.toast_timer = 3.0
            drain = 2.4 if (sprint and fwd > 0) else 1.0
            p.hunger = max(0.0, p.hunger - dt * drain * 100.0 / (8 * 3600.0))
            if p.hunger <= 0:
                p.hp = max(0.0, p.hp - dt * 2.0)
            elif p.hunger > 35 and p.hp < 100:
                p.hp = min(100.0, p.hp + dt * 0.4)
            self.hp, self.hunger, self.money = p.hp, p.hunger, p.money
        if self.state == "play" and not self.screens.is_open():
            self.autosave_timer += dt
            if self.autosave_timer >= 60.0:
                self._write_save(silent=True)
        if self.job:
            self.job["left"] -= dt
            if self.job["left"] <= 0:
                self._finish_job()
        if self.bike:
            self.bike["time"] += dt
        self.metro.tick(dt)
        if self.train_ride is not None:
            ride = self.train_ride
            ride["left"] -= dt
            if ride["left"] <= 0:
                if ride["phase"] == "move":
                    nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    if nxt is None:
                        self._alight()
                        return
                    ride["station"] = nxt or ride["station"]
                    ride["phase"] = "dwell"
                    ride["left"] = metro_mod.DWELL_SECONDS
                    ride["display"] = nxt
                    self.current_station = ride["station"]
                    self.toast = f"到达 {ride['station']} · 按 E 下车（车门 26 秒后关闭）"
                    self.toast_timer = 3.0
                    self._write_save(silent=True)
                else:
                    nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    if nxt is None:
                        self._alight()
                        return
                    ride["station"] = nxt or ride["station"]
                    ride["phase"] = "move"
                    ride["left"] = metro_mod.RIDE_SECONDS
                    ride["display"] = nxt
                if ride["phase"] == "move" and not getattr(self, "_train_open_air", False) and ride["left"] < metro_mod.RIDE_SECONDS * 0.55:
                    self._train_open_air = True
                    pos = self.player.pos.copy()
                    self.interior = interiors.build_train(self.gfx, ride["line"], open_air=True)
                    self.interior_title = f"{ride['station']} → {ride['display']} · 露天观景段"
                    self.player.pos = pos
                    self.toast = "列车驶入露天观景段 · 可以看窗外了"
                    self.toast_timer = 2.6
        if self.taxi_ride is not None:
            ride = self.taxi_ride
            ride["left"] -= dt
            t = 1.0 - max(0.0, ride["left"]) / max(0.001, ride["total"])
            p.pos[0] = ride["from"][0] + (ride["to"][0] - ride["from"][0]) * t
            p.pos[2] = ride["from"][1] + (ride["to"][1] - ride["from"][1]) * t
            p.pos[1] = 0.0
            p.cam_yaw = math.atan2(ride["to"][0] - p.pos[0], ride["to"][1] - p.pos[2])
            if ride["left"] <= 0:
                _sx, _sz = self._safe_arrival(p.pos[0], p.pos[2], colliders)
                p.pos[0], p.pos[2] = _sx, _sz
                self.toast = f"已到达 {ride['name']}"
                self.toast_timer = 2.4
                self.taxi_ride = None
        if self.mode == "city":
            self.traffic.update(dt, self.clock)
            if self.bus_ride is not None:
                _br = self.bus_ride
                _br["left"] -= dt
                _t = 1.0 - max(0.0, _br["left"]) / max(0.1, _br.get("total", 1.0))
                _from = _br.get("from")
                if _from:
                    p.pos[0] = _from[0] + (_br["pos"][0] - _from[0]) * _t
                    p.pos[2] = _from[1] + (_br["pos"][1] - _from[1]) * _t
                    p.cam_yaw = math.atan2(_br["pos"][0] - p.pos[0], _br["pos"][1] - p.pos[2])
                if _br["left"] <= 0:
                    _sx, _sz = self._safe_arrival(_br["pos"][0], _br["pos"][1], colliders)
                    p.pos = np.array([_sx, 0.0, _sz], F32)
                    p.vel[:] = 0
                    self.toast = f"已到达 {_br['name']}"
                    self.toast_timer = 2.6
                    self.bus_ride = None
            self.npcs.update(dt, p, colliders, self.npc_radius, self.city, self.clock,
                             target=getattr(self, "npc_count", None))
            self.bottles.update(p.pos, list(self.chunks.keys()), radius=70.0)
            self.tpcam.update(p, colliders, dt)
        else:
            _zone = getattr(self.interior, "escalator_zone", None)
            if _zone is not None:
                _x0, _z0, _x1, _z1, _dir = _zone
                if _x0 <= p.pos[0] <= _x1 and min(_z0, _z1) <= p.pos[2] <= max(_z0, _z1):
                    p.pos[2] += _dir * 6.0 * dt
                    if _dir > 0 and p.pos[2] >= max(_z0, _z1):
                        if getattr(self.interior, "kind", "") == "station":
                            if self.ticket and self.ticket_line == self.current_line:
                                self._enter_platform()
                            else:
                                p.pos[2] = min(_z0, _z1)
                                self.toast = "需要本站车票 · 请先在售票机买票"
                                self.toast_timer = 2.2
                        else:
                            self._exit_room()
                    elif _dir < 0 and p.pos[2] <= min(_z0, _z1):
                        self._exit_room()
            if getattr(self.interior, "kind", "") == "platform":
                self._refresh_platform_train()
            self.tpcam.update(p, colliders, min(dt, 0.05))
        self.fly_pos = p.pos.copy()
        if self.mode == "city":
            self.find_interaction(colliders)
        else:
            self.find_interior_interaction()

    def find_interaction(self, colliders):
        p = self.player
        best = None
        best_score = 1e9
        best_anchor_d = 1e9
        facing = np.array([math.sin(p.cam_yaw), math.cos(p.cam_yaw)], F32)
        for (ax, az, r, poi) in self._interact_points:
            dx = ax - p.pos[0]
            dz = az - p.pos[2]
            d = math.hypot(dx, dz)
            if d > r or d < 0.05:
                continue
            dot = (dx * facing[0] + dz * facing[1]) / d
            if dot < 0.15:
                continue
            score = d / r
            if score < best_score:
                best = poi
                best_score = score
                best_anchor_d = d
        bottle = self.bottles.nearest(p.pos) if self.mode == "city" else None
        if bottle is not None:
            bd = math.hypot(bottle[1] - p.pos[0], bottle[2] - p.pos[2])
            if best is None or bd < best_anchor_d - 0.3:
                self.near_bottle = bottle
                self.nearby = None
                self.prompt = "[E] 拾取 空瓶子（%d）" % self.inventory.bottle_count()
                return
        self.near_bottle = None
        self.nearby = best
        if best is None:
            self.prompt = ""
            return
        k = best.kind
        labels = {
            "shop": "[E] 进入 %s" % best.name,
            "metro_entrance": "[E] 进入 %s · %d号线" % (best.data.get("station", ""),
                                                          int(best.data.get("line", 1))),
            "bike": "[E] 租用共享单车 · 24 小时 · 1.5$/分钟",
            "office": "[E] 东河物业 · 购房 $100",
            "compound": "[E] %s" % best.name,
            "recruitment": "[E] 超市宣传员招募 · 5$/5分钟",
            "construction": "[E] %s · 施工告示" % best.name,
            "park": "[E] %s" % best.name,
            "plaza": "[E] %s" % best.name,
            "scenic": "[E] %s" % best.name,
            "university": "[E] %s" % best.name,
            "school": "[E] %s" % best.name,
            "recycle": "[E] %s · 出售空瓶子" % best.name,
            "vehicle": "[E] %s · 购车" % best.name,
            "vehicle_charge": "[E] %s · 充电 $5" % best.name,
            "checkpoint": "[E] %s · 缴纳 $1 通行费" % best.name,
            "4s": "[E] %s · 购车" % best.name,
            "bus_stop": "[E] %s · 公交乘车" % best.name,
            "district_gate": "[E] %s" % best.name,
            "resort_dock": "[E] %s · 登岛" % best.name,
        }
        if k == "compound":
            if self.house_owned and (not self.house_name or self.house_name == best.name):
                self.prompt = "[E] %s · 回家" % best.name
            else:
                self.prompt = "[E] %s · 物业购房 $100" % best.name
            return
        self.prompt = labels.get(k, "[E] %s" % best.name)

    def find_interior_interaction(self):
        if self.interior is None:
            self.prompt = ""
            return
        p = self.player
        it = self.interior.nearest(p.pos)
        if it is None and getattr(self.interior, "kind", "") == "train":
            it = {"action": "train_door", "label": "车门", "x": 0.0, "z": 0.0, "r": 999.0}
        if it is None and getattr(self.interior, "kind", "") == "platform":
            # standing anywhere on the platform: E still boards when a train is in
            it = {"action": "metro_wait", "label": "候车", "x": 0.0, "z": 0.0, "r": 999.0}
        self.nearby_interior = it
        if it and it.get("action") == "metro_wait":
            station = self.current_station or "三奇站"
            line = self.current_line
            tr = self.metro.train_at(station, line)
            if tr is None:
                self.prompt = self.metro.status_text(station, line) + " · 车门开启后按 E 上车"
                return
            if tr.door_open:
                term = self.metro.terminal_name(line, tr.direction)
                nxt = self.metro.next_station(station, line, tr.direction) or term
                self.prompt = f"[E] 上车 · 开往 {term}（下一站 {nxt}）"
            else:
                self.prompt = "车门即将关闭，请等下一班"
            return
        self.prompt = f"[E] {it['label']}" if it else ""

    def interact(self):
        if self.mode == "interior":
            self._interact_interior()
            return
        if self.near_bottle is not None and not self.screens.is_open():
            self._pick_bottle(self.near_bottle)
            self.near_bottle = None
            return
        poi = self.nearby
        if poi is None:
            return
        kind = poi.kind
        if kind == "shop":
            self._enter_shop(poi)
        elif kind == "metro_entrance":
            self._enter_station(poi)
        elif kind == "office":
            self.screens.open(ui.property_screen(self))
            self.state = "property"
        elif kind == "compound":
            self.property_target = poi.name
            if self.house_owned and (not self.house_name or self.house_name == poi.name):
                self._enter_home()
            else:
                self.screens.open(ui.property_screen(self))
                self.state = "property"
        elif kind == "recruitment":
            self.screens.open(ui.job_screen(self, poi))
            self.state = "job"
        elif kind == "construction":
            self.toast = f"{poi.name}：围栏施工中，暂缓开通"
            self.toast_timer = 3.0
        elif kind == "recycle":
            self.screens.open(ui.recycle_screen(self))
            self.state = "recycle"
        elif kind == "vehicle":
            self.screens.open(ui.vehicle_screen(self))
            self.state = "vehicle"
        elif kind == "checkpoint":
            if self.checkpoint_pass:
                self.toast = "通行费已缴 · 可以前往其他城市（F7）"
            elif self.player.money >= 1.0:
                self.player.money -= 1.0
                self.money = self.player.money
                self.checkpoint_pass = True
                self._write_save(silent=True)
                self.toast = "已缴纳 $1 通行费 · 按 F7 前往其他城市"
            else:
                self.toast = "钱不够（通行费 $1）"
            self.toast_timer = 3.0
        elif kind == "4s":
            self.screens.open(ui.vehicle_screen(self))
            self.state = "vehicle"
        elif kind == "vehicle_charge":
            if self.player.money >= 5.0:
                self.player.money -= 5.0
                self.money = self.player.money
                self.vehicle_battery = 100.0
                self._write_save(silent=True)
                self.toast = "充电完成 · 电量 100%（-$5.00）"
            else:
                self.toast = "钱不够（充电 $5）"
            self.toast_timer = 2.4
        elif kind == "resort_dock":
            self._enter_resort()
        elif kind == "bus_stop":
            self.screens.open(ui.bus_screen(self))
            self.state = "bus"
        elif kind == "district_gate":
            self._enter_district(poi)
        elif kind == "resort_dock":
            self._enter_resort()
        elif kind == "bike":
            if not self.bike and not self.clock.is_open(poi.data.get("open", "0:00"), poi.data.get("close", "23:59")):
                self.toast = f"{poi.name} 已结束营业（{poi.data.get('open')}—{poi.data.get('close')}）"
                self.toast_timer = 2.5
                return
            self._toggle_bike(poi)
        elif kind == "park":
            self.toast = f"{poi.name} · 城市公园"
            self.toast_timer = 2.0
        elif kind == "plaza":
            self._enter_plaza()
        elif kind == "scenic":
            self.toast = "北海道3级保护景区 · 请勿破坏植被"
            self.toast_timer = 2.5
        elif kind == "university":
            self.toast = "雨特萨大学 · 上课时间 6:00-6:20，放学 18:00-18:20"
            self.toast_timer = 3.0
        elif kind == "school":
            self.toast = "小学 · 早自习 7:25-8:19，放学 16:15-16:45"
            self.toast_timer = 3.0
        else:
            self.toast = poi.name
            self.toast_timer = 1.5

    def _toggle_bike(self, poi):
        if self.bike:
            minutes = max(1, int(math.ceil(self.bike["time"] / 60.0)))
            cost = minutes * config.BIKE_RATE_PER_MIN
            self.player.money = max(0.0, self.player.money - cost)
            self.money = self.player.money
            self.bike = None
            self.player.bike = None
            self.toast = f"还车 · 骑行 {minutes} 分钟 · ${cost:.2f}"
            self.toast_timer = 3.0
        else:
            if self.player.money < config.BIKE_RATE_PER_MIN:
                self.toast = "余额不足"
                self.toast_timer = 1.5
                return
            self.bike = {"station": poi.name, "time": 0.0}
            self.player.bike = True
            self.toast = f"已租共享单车 · {poi.name} · 1.5$/分钟"
            self.toast_timer = 2.5

    # ------------------------------------------------------------------ interior
    def _apply_entitlements(self, ids):
        added = []
        known = set(config.DLC)
        for raw in ids or []:
            iid = str(raw or "")
            if isinstance(raw, dict):
                iid = str(raw.get("id") or raw.get("productId") or raw.get("itemId") or "")
            if iid not in config.DLC:
                # tolerate store ids like .../arica-kingdom-dlc-metro-2 or with suffixes
                for cand in known:
                    if cand in iid:
                        iid = cand
                        break
                else:
                    continue
            if iid not in self.owned_dlc:
                added.append(iid)
            self.owned_dlc.add(iid)
            for sub in config.DLC.get(iid, {}).get("bundle", []):
                self.owned_dlc.add(sub)
        if added:
            self._save_entitlements()
            print("DLC synced", added)
            self.toast = "已同步商店购买：" + "、".join(config.DLC[i]["name"] for i in added)
            self.toast_timer = 3.2
        return added

    def _sync_store_purchases(self):
        token = self.vtx_token
        if not token or getattr(self, "_store_sync_running", False):
            return

        self._store_sync_running = True

        def run():
            ids = []
            try:
                from . import vtx_sdk
                api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
                api.set_token(token)
                me = api.me()
                acc = me.get("account") or {}
                for entry in (acc.get("library") or []):
                    iid = entry.get("id") if isinstance(entry, dict) else entry
                    if iid:
                        ids.append(str(iid))
                for dev in (acc.get("xosDevices") or []) + ([acc.get("xos")] if acc.get("xos") else []):
                    if isinstance(dev, dict):
                        pid = str(dev.get("productId") or "")
                        if pid.startswith("arica-kingdom"):
                            ids.append(pid)
            except Exception as exc:
                print("store sync error", exc)
            self._store_sync_ids = ids
            self._store_sync_running = False

        import threading
        threading.Thread(target=run, daemon=True).start()

    def _line_unlocked(self, line):
        if line <= 1 or self.grant_all:
            return True
        if "arica-kingdom-dlc-metro-collection" in self.owned_dlc:
            return True
        return f"arica-kingdom-dlc-metro-{line}" in self.owned_dlc

    def _enter_shop(self, poi):
        shop = poi.data["shop"]
        self._save_return()
        self.interior = interiors.build_shop_scene(self.gfx, shop)
        self._enter_room(self.interior, f"{shop.name}")
        self.toast = f"进入 {shop.name}"
        self.toast_timer = 2.0

    def _enter_station(self, poi):
        station = poi.data.get("station", "三奇站")
        line = int(poi.data.get("line", 1))
        if not self._line_unlocked(line):
            self._sync_store_purchases()
            self.toast = f"{line}号线需 DLC · 正在同步商店购买，稍后再按一次 E"
            self.toast_timer = 3.2
            self.screens.open(ui.dlc_screen(self))
            self.state = "dlc"
            return
        self._save_return()
        self.current_station = station
        self.current_line = line
        self._enter_room(interiors.build_station_hall(self.gfx, station, line),
                         f"{station} · {line}号线站厅")
        self.toast = f"{station} · {line}号线"
        self.toast_timer = 2.5

    def _enter_home(self):
        self._save_return()
        self._enter_room(interiors.build_home(self.gfx), "东河小区 · 我的家")

    def _save_return(self):
        self.return_pos = self.player.pos.copy()
        self.return_yaw = self.player.yaw
        self.mode = "interior"

    def _enter_room(self, room, title):
        self.interior = room
        self.interior_title = title
        p = self.player
        sx, sy, sz = room.spawn
        p.pos = np.array([sx, sy, sz], F32)
        inward = getattr(room, "spawn_yaw", None)
        p.cam_yaw = math.pi if inward is None else inward
        p.cam_pitch = -0.1
        p.yaw = 0.0
        p.vel[:] = 0
        self.mode = "interior"
        self.fade = 0.0 if CLI["shot"] else 0.7
        self.screens.close()
        self.state = "play"

    def _enter_platform(self):
        station = self.current_station or "三奇站"
        line = self.current_line
        tr = self.metro.train_at(station, line)
        state = None if tr is None else bool(tr.door_open)
        self._plat_train_state = state
        self._enter_room(interiors.build_platform(self.gfx, station, train_state=state, line=line),
                         f"{station} · {line}号线站台")
        self.toast = "站台 · 等列车进站，车门开启后按 E 上车"
        self.toast_timer = 3.0

    def _refresh_platform_train(self):
        station = self.current_station or "三奇站"
        line = self.current_line
        hold = getattr(self, "_plat_hold", 0.0)
        if hold > 0:
            self._plat_hold = max(0.0, hold - 0.016)
            tr = self.metro.train_at(station, line)
            state = True if tr is not None else bool(self._plat_train_state)
        else:
            tr = self.metro.train_at(station, line)
            state = None if tr is None else bool(tr.door_open)
        if state == getattr(self, "_plat_train_state", "unset"):
            return
        self._plat_train_state = state
        pos = self.player.pos.copy()
        self.interior = interiors.build_platform(self.gfx, station, train_state=state, line=line)
        self.interior_title = f"{station} · {line}号线站台"
        self.player.pos = pos

    def _exit_room(self):
        if self.mode == "interior" and self.interior is not None and getattr(self.interior, "kind", "") in ("platform", "train"):
            # back to station hall
            station = self.current_station or "三奇站"
            line = self.current_line
            self._enter_room(interiors.build_station_hall(self.gfx, station, line),
                             f"{station} · {line}号线站厅")
            return
        if self.return_pos is not None:
            self.player.pos = self.return_pos.copy()
            self.player.yaw = self.return_yaw
        self.mode = "city"
        self.resort_inside = False
        self.interior = None
        self.train_ride = None
        self.fade = 0.0 if CLI["shot"] else 0.7
        self.state = "play"

    def _interact_interior(self):
        it = getattr(self, "nearby_interior", None)
        if it is None:
            return
        action = it.get("action")
        if action == "exit":
            self._exit_room()
        elif action == "mall_shop":
            idx = int(it.get("index", 0))
            shop = self.interior.shops[idx]
            self.screens.open(ui.shop_screen(self, shop))
            self.state = "shop"
        elif action == "district_shop":
            shop = interiors.SimpleShop("社区商店", "商店", [("矿泉水", 2.0, 2, "drink"),
                    ("面包", 3.0, 10, "food"), ("能量饮料", 5.0, 4, "drink"),
                    ("手电筒", 8.0, 0, "tool")])
            self.screens.open(ui.shop_screen(self, shop))
            self.state = "shop"
        elif action == "district_recycle":
            self.player.money += 0.5
            self.money = self.player.money
            self.toast = "废品回收点：售出空瓶 +$0.50"
            self.toast_timer = 2.2
        elif action == "mall_info":
            self.toast = it.get("label", "")
            self.toast_timer = 2.0
        elif action == "shop_counter":
            self.screens.open(ui.shop_screen(self, self.interior.shop))
            self.state = "shop"
        elif action == "job_cashier":
            self.screens.open(ui.job_screen(self, self.interior.shop))
            self.state = "job"
        elif action == "metro_ticket":
            self.screens.open(ui.ticket_screen(self))
            self.state = "ticket"
        elif action == "metro_gate":
            if self.ticket and self.ticket_line == self.current_line:
                self._enter_platform()
            elif self.ticket:
                self.toast = "这张票是其他线路的 · 请在售票机买本站的票"
                self.toast_timer = 2.4
            else:
                self.toast = "请先在售票机买票（$1）"
                self.toast_timer = 2.2
        elif action == "metro_transfer":
            other = int(it.get("line", 1))
            station = self.current_station or "三奇站"
            self.current_line = other
            self._enter_room(interiors.build_station_hall(self.gfx, station, other),
                             f"{station} · {other}号线站厅")
            self.toast = f"换乘 {other}号线 · 买票后下站台"
            self.toast_timer = 2.8
        elif action == "metro_escalator":
            self.toast = "直接走上扶梯，会自动下到站台/回到站厅"
            self.toast_timer = 2.2
        elif action == "metro_exit":
            self._exit_room()
        elif action == "metro_stairs":
            if not self.ticket or self.ticket_line != self.current_line:
                self.toast = "需要本站车票才能进站 · 请先在售票机买票"
                self.toast_timer = 2.4
                return
            self._enter_platform()
        elif action == "sell_bottles":
            n = self.inventory.bottle_count()
            if n > 0:
                earn = n * config.BOTTLE_SELL_PRICE
                self.player.money += earn
                self.money = self.player.money
                self.inventory.remove_bottles(n)
                self.toast = f"卖出空瓶子 ×{n} · 获得 ${earn:.2f}"
                self.toast_timer = 2.6
            self.screens.open(ui.recycle_screen(self))
        elif action == "metro_map":
            self.screens.open(ui.map_screen(self))
        elif action == "metro_wait":
            self._try_board()
        elif action == "train_door":
            if self.train_ride is not None:
                self._alight()
            else:
                self.toast = "列车运行中 · 请等待到站"
                self.toast_timer = 1.5
        elif action == "resort_hotel":
            if self.resort_hotel_days > 0:
                self.resort_hotel_days -= 1
                self.player.hp = 100.0
                self.hp = 100.0
                self.player.hunger = min(100.0, self.player.hunger + 25)
                self.hunger = self.player.hunger
                self._write_save(silent=True)
                self.toast = f"酒店入住 · 已休息（剩余 {self.resort_hotel_days} 天）"
            else:
                self.toast = "请先在手机 APP 预订酒店（$75/天）"
            self.toast_timer = 3.0
        elif action == "resort_bar":
            if self.player.money >= 5.0:
                self.player.money -= 5.0
                self.money = self.player.money
                self.player.hunger = min(100.0, self.player.hunger + 12)
                self.hunger = self.player.hunger
                self.toast = "泳池吧 · 冰饮 +12 饱食（-$5）"
            else:
                self.toast = "钱不够"
            self.toast_timer = 2.0
        elif action == "home_sleep":
            self._write_save()
            self.player.hp = 100.0
            self.hp = 100.0
            self.player.hunger = min(100.0, self.player.hunger + 15)
            self.hunger = self.player.hunger
            self.toast = "睡了一觉 · 已保存"
            self.toast_timer = 3.0
        elif action == "home_food":
            if self.player.money >= 2.0:
                self.player.money -= 2.0
                self.money = self.player.money
                self.player.hunger = min(100.0, self.player.hunger + 18)
                self.hunger = self.player.hunger
                self.toast = "吃了点东西 · 饱食 +18"
            else:
                self.toast = "冰箱空了…"
            self.toast_timer = 2.0

    def _try_board(self):
        station = self.current_station or "三奇站"
        line = self.current_line
        tr = self.metro.train_at(station, line)
        if tr is None:
            self.toast = self.metro.status_text(station, line)
            self.toast_timer = 2.5
            return
        if not tr.door_open:
            self.toast = "车门即将关闭"
            self.toast_timer = 1.5
            return
        dest, mins = self.metro.ride_to(station, line)
        if dest is None:
            self.toast = "本方向暂无可达车站"
            self.toast_timer = 2.0
            return
        self.ticket = False
        self.ticket_line = 0
        self.train_ride = {"line": line, "station": station, "dir": tr.direction,
                           "phase": "move", "left": metro_mod.RIDE_SECONDS,
                           "display": dest}
        self._train_open_air = False
        self._enter_room(interiors.build_train(self.gfx, line), f"{station} → {dest} · {line}号线")
        self.mode = "train"
        term = self.metro.terminal_name(line, tr.direction)
        self.toast = f"已上车 · 开往 {term} 方向 · 按 E 下车"
        self.toast_timer = 3.2

    def _alight(self):
        ride = self.train_ride
        if ride is None:
            return
        line = ride["line"]
        station = ride["station"]
        self.current_line = line
        self.current_station = station
        self.train_ride = None
        self._plat_hold = 10.0
        self._plat_train_state = True
        self._enter_room(interiors.build_platform(self.gfx, station, line=line, train_state=True),
                         f"{station} · {line}号线站台")
        self.mode = "interior"
        self.toast = f"已在 {station} 下车"
        self.toast_timer = 2.4
        self._write_save(silent=True)

    def _arrive_train(self):
        dest = self.train_ride["dest"]
        line = self.train_ride.get("line", 1)
        self.current_station = dest
        self.current_line = line
        self._enter_room(interiors.build_platform(self.gfx, dest, line=line), f"{dest} · {line}号线站台")
        self.train_ride = None
        self.toast = f"到达 {dest}"
        self.toast_timer = 3.0

    # ------------------------------------------------------------------ render
    def _fb_size(self):
        """Real framebuffer size (updates on maximize / fullscreen / DPI change)."""
        try:
            fw, fh = int(self.wnd.buffer_width), int(self.wnd.buffer_height)
            if fw > 0 and fh > 0:
                return fw, fh
        except Exception:
            pass
        return self.ctx.screen.size

    def _sync_size(self):
        fw, fh = self._fb_size()
        if (fw, fh) != (self.gfx.width, self.gfx.height):
            self.gfx.resize(fw, fh)
            self.ui.resize(fw, fh)
            self.camera.width, self.camera.height = fw, fh
            # make sure the default framebuffer viewport matches right away
            self.ctx.viewport = (0, 0, fw, fh)
            print(f"VIEWPORT {fw}x{fh} (internal {self.gfx.width}x{self.gfx.height})")

    def on_render(self, time_s, frametime):
        self._sync_size()
        if not self.show_mouse and not CLI["shot"]:
            # belt and braces: keep the pointer off even if the backend resets it
            self._set_os_cursor(False)
        dt = min(frametime, 0.1)
        if getattr(self, "_pace_start", None) is None:
            self._pace_start = time.perf_counter()
        self.gfx.time += dt
        if self.state == "login":
            self._poll_login()
        if getattr(self, "_store_sync_ids", None):
            ids = self._store_sync_ids
            self._store_sync_ids = None
            self._apply_entitlements(ids)
        if self.playing:
            self.update_play(dt)
        elif not CLI["shot"] and self.state != "login":
            self.update_fly(dt)
        self.clock.tick(dt)
        self.update_sky(dt)
        self.update_view(dt)
        px, pz = self.fly_pos[0], self.fly_pos[2]
        if self.mode == "city":
            self.stream_city(px, pz)
            self.cull(px, pz)
        g = self.gfx
        g.skip_road = CLI.get("skip_road", False)
        g.bind_scene()
        if self.mode == "city":
            g.draw_sky(self.camera)
            g._last_cam = self.camera
            g.draw_ground()
            if g.has_shadow:
                g.shadow_begin(np.array([self.camera.pos[0], 0.0, self.camera.pos[2]], F32), 110.0)
                for chunk in self.visible_chunks:
                    if not chunk.shadow_vaos:
                        self.city.ensure_shadow_vaos(g, chunk)
                self.city.draw_shadow(g, self.visible_chunks, [])
                g.bind_scene()
                g.draw_sky(self.camera)
                g.draw_ground()
            if g.rt:
                self.render_reflection(dt)
                g.bind_scene()
                g.draw_sky(self.camera)
                g._last_cam = self.camera
                g.draw_ground()
            if not CLI["no_city"]:
                self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)
                _veh = None
                if self.bus_ride is not None:
                    _veh = (self.player.pos, self.player.cam_yaw, "bus")
                elif self.taxi_ride is not None:
                    _veh = (self.player.pos, self.player.cam_yaw, "taxi")
                elif self.vehicle and self.riding and self.mode == "city":
                    _nm = self.vehicle.get("name", "")
                    _veh = (self.player.pos, self.player.yaw,
                            "car" if "雨琦" in _nm else ("电动车" in _nm))
                self.traffic.draw(self.camera, g.night, _veh)
                self.bottles.draw(self.camera, self.player.pos, g.night)
                if self.preset == "high":
                    self.city.draw_far(g, self.camera)
        else:
            self.ctx.clear(0.01, 0.011, 0.015, 1.0, depth=1.0)
            g._last_cam = self.camera
            if self.interior is not None:
                old_fog = g.fog_density
                g.fog_density = min(old_fog, 0.0006)
                self.interior.draw(self.camera)
                g.fog_density = old_fog
            self._draw_interior_npcs()
        if self.playing:
            self.draw_player(dt)
        if self.mode == "city":
            self.npcs.draw(self.camera)
        if CLI.get("auto_e") and self.frames == 12:
            print("AUTOE prompt=", repr(self.prompt), "near=", getattr(self.nearby, "name", None),
                  "bottle=", self.near_bottle)
            self.interact()
            print("AUTOE after mode=", self.mode, "state=", self.state,
                  "interior=", getattr(self.interior, "title", None))
        g.render_post(self.exposure, 1.03)
        if CLI.get("no_hud"):
            if self.fade > 0 and not CLI["shot"]:
                pass
            self.frames += 1
            if CLI["shot"]:
                self.loading_frames += 1
                if self.loading_frames >= CLI["frames"] and not self.shot_done:
                    self.shot_done = True
                    self.save_shot()
                    self.wnd.close()
            return
        if CLI.get("debug_shadow") and g.has_shadow:
            self.ctx.disable(moderngl.DEPTH_TEST)
            prog = g.programs["depthview"]
            if getattr(self, "_dbg_vao", None) is None:
                self._dbg_vao = self.ctx.vertex_array(prog, [(g.fs_quad, "2f", "in_pos")])
            prog["u_depth"].value = 0
            g.shadow_tex.use(0)
            self.ctx.viewport = (0, 0, 300, 300)
            self._dbg_vao.render(moderngl.TRIANGLES, vertices=3)
            self.ctx.viewport = (0, 0, g.width, g.height)
        self.draw_hud(frametime)
        self.screens.draw(self.ui, self)
        if self.fade > 0 and not CLI["shot"]:
            a = min(1.0, self.fade)
            self.ui.begin()
            self.ui.rect(0, 0, self.ui.w, self.ui.h, (0.0, 0.0, 0.0, a))
            self.ui.flush()
            self.fade = max(0.0, self.fade - dt * 3.0)
        self.ui.flush()
        self.frames += 1
        if dt > 0:
            now = time.perf_counter()
            real_dt = max(1e-4, now - getattr(self, "_last_frame_time", now))
            self._last_frame_time = now
            self.fps_accum += 1.0 / real_dt
            self.fps_count += 1
            if self.fps_count >= 8:
                self.fps = self.fps_accum / self.fps_count
                self.fps_accum = 0.0
                self.fps_count = 0
        self._cap_fps(frametime)
        if CLI.get("debug_fps") and self.frames in (20, 21, 22, 23, 24, 25):
            print("FPSDBG cap", self.fps_cap, "ft", round(frametime, 4), "real", round(real_dt, 4), "fps", round(self.fps, 1))
        if CLI["shot"]:
            self.loading_frames += 1
            if self.loading_frames >= CLI["frames"] and not self.shot_done:
                self.shot_done = True
                self.save_shot()
                self.wnd.close()

    def render_reflection(self, dt):
        g = self.gfx
        g.ensure_reflection()
        cam = self.camera
        rc = self.refl_cam if getattr(self, "refl_cam", None) is not None else Camera(cam.width, cam.height)
        self.refl_cam = rc
        rc.width, rc.height = cam.width // 2, cam.height // 2
        rc.fov, rc.near, rc.far = cam.fov, cam.near, cam.far
        rc.pos = np.array([cam.pos[0], -cam.pos[1], cam.pos[2]], F32)
        rc.target = np.array([cam.target[0], -cam.target[1], cam.target[2]], F32)
        rc.update()
        g.refl_fbo.use()
        self.ctx.viewport = (0, 0, g.refl_tex.size[0], g.refl_tex.size[1])
        self.ctx.clear(0.02, 0.03, 0.05, 1.0, depth=1.0)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.enable(moderngl.CULL_FACE)
        self.ctx.cull_face = "front"
        g.rt = False
        g.draw_sky(rc)
        g._last_cam = rc
        g.draw_ground()
        if not CLI["no_city"]:
            self.city.draw(g, rc, self.visible_chunks, self.visible_landmarks)
        g.rt = True
        self.ctx.cull_face = "back"

    def _cap_fps(self, frametime):
        cap = self.fps_cap
        if not cap or cap <= 0:
            self._pace_start = time.perf_counter()
            return
        now = time.perf_counter()
        target = 1.0 / cap
        wait = target - (now - getattr(self, "_pace_start", now))
        if 0.0 < wait <= target:
            time.sleep(wait)
        self._pace_start = time.perf_counter()

    def _draw_interior_npcs(self):
        if self.interior is None:
            return
        chars = self.npcs.chars
        chars.begin()
        for npc in getattr(self.interior, "npcs", []):
            chars.add_character(npc["x"], 0.0, npc["z"], npc["yaw"], 0.0, False,
                                npc["skin"], npc["shirt"], npc["pants"], npc["hair"])
        chars.draw(self.camera)

    def draw_player(self, dt):
        if CLI.get("hide_player"):
            return
        p = self.player
        self.npcs.chars.begin()
        self.npcs.chars.add_character(p.pos[0], p.pos[1], p.pos[2], p.yaw, p.phase, p.moving,
                                      p.skin, p.shirt, p.pants, p.hair)
        self.npcs.chars.draw(self.camera)

    def update_view(self, dt):
        cam = self.camera
        cam.width, cam.height = self._fb_size()
        cam.fov = config.QUALITY[self.preset]["fov"]
        if not self.playing:
            fwd = np.array([math.sin(self.yaw) * math.cos(self.pitch), math.sin(self.pitch),
                            math.cos(self.yaw) * math.cos(self.pitch)], F32)
            cam.pos = self.fly_pos
            cam.target = self.fly_pos + fwd
            cam.update()

    # ------------------------------------------------------------------ HUD
    def draw_line1_badge(self, ui, x, y, size=18.0, line=None):
        line = self.current_line if line is None else line
        col = W.LINE_COLORS.get(line, (0.86, 0.17, 0.13))
        ui.rect(x, y, size, size, (col[0], col[1], col[2], 1.0), 3)
        ui.text(str(line), x + size * 0.5, y + size * 0.06, size * 0.72, (1.0, 1.0, 1.0, 1.0),
                bold=True, align="center", shadow=False)

    def draw_hud(self, frametime):
        if CLI.get("hide_hud"):
            return
        ui = self.ui
        w, h = ui.w, ui.h
        ui.begin()
        if self.search_active:
            pw2, ph2 = 560, 420
            px2, py2 = w / 2 - pw2 / 2, h / 2 - ph2 / 2
            ui.rect(0, 0, w, h, (0.01, 0.02, 0.04, 0.6))
            ui.panel(px2, py2, pw2, ph2, (0.03, 0.04, 0.06, 0.97), 14)
            ui.text("搜索地点（输入名称）", px2 + 24, py2 + 22, 20, (1.0, 0.92, 0.72, 1.0), bold=True, shadow=False)
            ui.rect(px2 + 24, py2 + 60, pw2 - 48, 44, (0.06, 0.08, 0.12, 1.0), 8)
            ui.text(self.search_text or "输入店名/站名/小区名…", px2 + 38, py2 + 72, 18,
                    (0.9, 0.95, 1.0, 1.0) if self.search_text else (0.45, 0.5, 0.58, 1.0), shadow=False)
            for i, poi in enumerate(self.search_results[:8]):
                yy = py2 + 120 + i * 32
                ui.text(poi.name, px2 + 30, yy, 15, (0.85, 0.9, 1.0, 1.0), shadow=False)
                ui.text(f"({poi.x:.0f}, {poi.z:.0f})", px2 + pw2 - 130, yy, 12, (0.6, 0.7, 0.85, 0.9), shadow=False)
            ui.text("Enter 选中   Esc 关闭", px2 + 24, py2 + ph2 - 30, 12, (0.6, 0.68, 0.8, 0.9), shadow=False)
        if self.bus_ride is not None:
            ui.rect(0, 0, w, 46, (0.04, 0.05, 0.07, 0.9))
            ui.rect(0, h - 170, w, 170, (0.05, 0.06, 0.08, 0.94))
            ui.rect(0, h - 170, w, 8, (0.35, 0.45, 0.55, 0.8))
            ui.text("公交车 · 车内第一人称", w / 2, 14, 14, (0.9, 0.95, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.bus_ride['name']} · {int(self.bus_ride['left'] + 1)} 秒", w / 2, h - 150, 13,
                    (0.75, 0.88, 1.0, 0.95), align="center", shadow=False)
            for _sx in (w * 0.18, w * 0.82):
                ui.rect(_sx - 3, 46, 6, h - 216, (0.10, 0.12, 0.16, 0.9))
        if self.taxi_ride is not None:
            ui.rect(0, h - 150, w, 150, (0.03, 0.035, 0.05, 0.92))
            ui.rect(0, h - 150, w, 6, (0.2, 0.3, 0.45, 0.9))
            ui.text("出租车 · 第一人称", w / 2, h - 132, 14, (0.85, 0.9, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.taxi_ride['name']} · {int(self.taxi_ride['left'] + 1)} 秒", w / 2, h - 110, 13,
                    (0.7, 0.85, 1.0, 0.95), align="center", shadow=False)
            for sx in (40, w - 40):
                ui.rect(sx - 8, 120, 8, h - 280, (0.08, 0.1, 0.14, 0.9))
        if self.search_active:
            pw2, ph2 = 560, 420
            px2, py2 = w / 2 - pw2 / 2, h / 2 - ph2 / 2
            ui.rect(0, 0, w, h, (0.01, 0.02, 0.04, 0.6))
            ui.panel(px2, py2, pw2, ph2, (0.03, 0.04, 0.06, 0.97), 14)
            ui.text("搜索地点（输入名称）", px2 + 24, py2 + 22, 20, (1.0, 0.92, 0.72, 1.0), bold=True, shadow=False)
            ui.rect(px2 + 24, py2 + 60, pw2 - 48, 44, (0.06, 0.08, 0.12, 1.0), 8)
            ui.text(self.search_text or "输入店名/站名/小区名…", px2 + 38, py2 + 72, 18,
                    (0.9, 0.95, 1.0, 1.0) if self.search_text else (0.45, 0.5, 0.58, 1.0), shadow=False)
            for i, poi in enumerate(self.search_results[:8]):
                yy = py2 + 120 + i * 32
                ui.text(poi.name, px2 + 30, yy, 15, (0.85, 0.9, 1.0, 1.0), shadow=False)
                ui.text(f"({poi.x:.0f}, {poi.z:.0f})", px2 + pw2 - 130, yy, 12, (0.6, 0.7, 0.85, 0.9), shadow=False)
            ui.text("Enter 选中   Esc 关闭", px2 + 24, py2 + ph2 - 30, 12, (0.6, 0.68, 0.8, 0.9), shadow=False)
        if self.bus_ride is not None:
            ui.rect(0, 0, w, 46, (0.04, 0.05, 0.07, 0.9))
            ui.rect(0, h - 170, w, 170, (0.05, 0.06, 0.08, 0.94))
            ui.rect(0, h - 170, w, 8, (0.35, 0.45, 0.55, 0.8))
            ui.text("公交车 · 车内第一人称", w / 2, 14, 14, (0.9, 0.95, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.bus_ride['name']} · {int(self.bus_ride['left'] + 1)} 秒", w / 2, h - 150, 13,
                    (0.75, 0.88, 1.0, 0.95), align="center", shadow=False)
            for _sx in (w * 0.18, w * 0.82):
                ui.rect(_sx - 3, 46, 6, h - 216, (0.10, 0.12, 0.16, 0.9))
        if self.taxi_ride is not None:
            ui.rect(0, h - 150, w, 150, (0.03, 0.035, 0.05, 0.92))
            ui.rect(0, h - 150, w, 6, (0.2, 0.3, 0.45, 0.9))
            ui.text("出租车 · 第一人称", w / 2, h - 132, 14, (0.85, 0.9, 1.0, 0.95), align="center", shadow=False)
            ui.text(f"前往 {self.taxi_ride['name']} · {int(self.taxi_ride['left'] + 1)} 秒", w / 2, h - 110, 13,
                    (0.7, 0.85, 1.0, 0.95), align="center", shadow=False)
            for sx in (40, w - 40):
                ui.rect(sx - 8, 120, 8, h - 280, (0.08, 0.1, 0.14, 0.9))
        if self.state == "worldmap":
            self.draw_worldmap(ui, w, h)
            return
        if self.state == "login":
            self.draw_login()
            return
        ui.panel(14, 12, 168, 30, (0.02, 0.03, 0.05, 0.62), 8)
        ui.text(f"{self.fps:5.1f} FPS", 26, 19, 15, (0.55, 1.0, 0.72, 1.0), bold=True, shadow=False)
        ui.text(config.QUALITY[self.preset]["label"], 126, 21, 12, (0.75, 0.82, 0.92, 0.9), shadow=False)
        if self.sky is not None:
            wea = self.weather_now
            hour = self.forced_hour if self.forced_hour is not None else self.clock.hour
            hh = int(hour) % 24
            mm = int((hour - int(hour)) * 60)
            ui.panel(w - 336, 12, 322, 30, (0.02, 0.03, 0.05, 0.62), 8)
            ui.text(f"{hh:02d}:{mm:02d}  {wea.label}  {wea.temperature:.0f}°C", w - 322, 19, 14,
                    (0.95, 0.93, 0.85, 1.0), shadow=False)
            ui.text(wea.source, w - 100, 21, 10, (0.55, 0.63, 0.75, 0.8), shadow=False)
            ui.text(self.clock.date_text(), w - 322, 48, 12, (0.8, 0.85, 0.92, 0.75))
        if self.playing:
            p = self.player
            ui.panel(w // 2 - 92, 12, 184, 30, (0.02, 0.03, 0.05, 0.62), 8)
            ui.text(f"$ {p.money:,.2f}", w // 2, 19, 15, (0.55, 0.95, 0.65, 1.0), bold=True, align="center", shadow=False)
            if self.account_name:
                ui.text(f"VTX · {self.account_name}", w // 2, 48, 11, (0.65, 0.78, 0.95, 0.9),
                        align="center", shadow=False)
            bx, by = 22, h - 92
            ui.panel(bx - 8, by - 8, 300, 74, (0.02, 0.03, 0.05, 0.55), 10)
            ui.text("HP", bx, by, 12, (0.85, 0.45, 0.45, 0.95), bold=True)
            ui.rect(bx + 30, by + 1, 230, 11, (0.15, 0.16, 0.18, 0.9), 5)
            ui.rect(bx + 30, by + 1, 230 * p.hp / 100.0, 11, (0.86, 0.22, 0.26, 1.0), 5)
            ui.text(f"{p.hp:.0f}/100", bx + 268, by - 1, 10, (0.95, 0.9, 0.9, 0.9), shadow=False)
            ui.text("饱食", bx, by + 28, 12, (0.95, 0.78, 0.4, 0.95), bold=True)
            ui.rect(bx + 30, by + 29, 230, 11, (0.15, 0.16, 0.18, 0.9), 5)
            ui.rect(bx + 30, by + 29, 230 * p.hunger / 100.0, 11, (0.95, 0.66, 0.22, 1.0), 5)
            ui.text(f"{p.hunger:.0f}%", bx + 268, by + 27, 10, (0.95, 0.9, 0.9, 0.9), shadow=False)
            if self.vehicle and getattr(self, "riding", False):
                ui.text(f"电量 {self.vehicle_battery:.0f}%", bx + 210, by - 22, 11,
                        (0.55, 0.95, 0.75, 0.95), shadow=False)
                ui.text(f"{getattr(self.player, 'vehicle_speed', 0):.1f} m/s", bx + 300, by - 22, 11,
                        (1.0, 0.88, 0.55, 0.95), shadow=False)
            if getattr(self, "sprinting", False):
                ui.text("助跑中", bx + 30, by - 22, 11, (0.55, 0.95, 1.0, 0.95), shadow=False)
            if self.prompt and self.state == "play" and not self.screens.is_open():
                tw = ui.measure(self.prompt, 16)
                ui.panel(w // 2 - tw / 2 - 18, h - 168, tw + 36, 38, (0.02, 0.03, 0.05, 0.78), 10)
                ui.text(self.prompt, w // 2, h - 158, 16, (1.0, 0.95, 0.8, 1.0), align="center", shadow=False)
            if getattr(self.interior, "kind", "") == "resort":
                ui.text("APRICTRA 度假岛 · 5 km² · 酒店 %d 天" % self.resort_hotel_days,
                        20, 56, 14, (0.95, 0.90, 0.70, 0.95))
            elif self.mode == "interior":
                kiosk = getattr(self.interior, "kind", "")
                if kiosk in ("station", "platform", "train"):
                    self.draw_line1_badge(ui, 20, 52, 20)
                    ui.text(self.interior_title, 48, 56, 15, (0.95, 0.92, 0.8, 0.95))
                else:
                    ui.text(self.interior_title, 20, 56, 15, (0.95, 0.92, 0.8, 0.95))
                if getattr(self.interior, "kind", "") == "station":
                    hint = "① 左侧售票机买票 $1   ② 闸机   ③ 楼梯/电梯下站台"
                    tw = ui.measure(hint, 13)
                    ui.panel(20, 80, tw + 24, 30, (0.02, 0.03, 0.05, 0.65), 8)
                    ui.text(hint, 32, 88, 13, (0.85, 0.92, 1.0, 0.95), shadow=False)
                if getattr(self.interior, "kind", "") == "platform":
                    hint = "等列车进站 → 车门开启时按 E 上车"
                    tw = ui.measure(hint, 13)
                    ui.panel(20, 80, tw + 24, 30, (0.02, 0.03, 0.05, 0.65), 8)
                    ui.text(hint, 32, 88, 13, (0.85, 0.92, 1.0, 0.95), shadow=False)
            if self.mode == "interior" and getattr(self.interior, "kind", "") == "platform":
                station = self.current_station or "三奇站"
                line = self.current_line
                ui.panel(w - 430, h - 150, 414, 78, (0.02, 0.03, 0.05, 0.78), 10)
                ui.text(self.metro.status_text(station, line), w - 414, h - 138, 15, (0.80, 0.92, 1.0, 1.0), shadow=False)
                tr = self.metro.train_at(station, line)
                if tr is not None and tr.door_open:
                    ui.text("车门开启 · 按 E 上车", w - 414, h - 114, 12, (0.55, 1.0, 0.65, 1.0), shadow=False)
                else:
                    ui.text("票价 $1 · 下一站按 E 上车", w - 414, h - 114, 11, (0.65, 0.72, 0.8, 0.9), shadow=False)
                ui.text("黄线外候车 · 上车后自动前往对向站", w - 414, h - 94, 11, (0.55, 0.62, 0.72, 0.9), shadow=False)
            if self.train_ride:
                ride = self.train_ride
                ui.panel(w // 2 - 250, 58, 500, 46, (0.03, 0.05, 0.09, 0.8), 10)
                left = max(0, int(ride["left"] + 1))
                if ride["phase"] == "dwell":
                    msg = f"已到 {ride['station']} · 按 E 下车 · 车门 {left} 秒后关闭"
                else:
                    nxt = self.metro.next_station(ride["station"], ride["line"], ride["dir"])
                    msg = f"{ride['line']}号线 → {nxt or '终点'} · 约 {left} 秒到站 · 到站后按 E 下车"
                ui.text(msg, w // 2, 70, 14, (0.80, 0.92, 1.0, 1.0), align="center", shadow=False)
            if self.job:
                ui.panel(w // 2 - 150, 96, 300, 34, (0.05, 0.07, 0.10, 0.82), 8)
                left = max(0, int(self.job["left"]))
                ui.text(f"{self.job['name']}工作中 · {left // 60:02d}:{left % 60:02d}", w // 2, 105, 13,
                        (0.95, 0.9, 0.7, 1.0), align="center", shadow=False)
            if self.bus_ride:
                left = max(0, int(self.bus_ride["left"] + 1))
                ui.panel(w // 2 - 190, 96, 380, 34, (0.05, 0.07, 0.10, 0.82), 8)
                ui.text(f"公交前往 {self.bus_ride['name']} · {left} 秒", w // 2, 105, 13,
                        (0.85, 0.95, 1.0, 1.0), align="center", shadow=False)
            if self.vehicle:
                ui.text(("骑行中 · %s" % self.vehicle["name"]) if self.riding else ("座驾：%s（V 上车）" % self.vehicle["name"]),
                        20, 76, 12, (0.95, 0.75, 0.95, 0.9))
            if self.bike:
                mins = int(self.bike["time"] / 60.0)
                ui.text(f"共享单车 · {mins} 分钟 · ${mins * 1.5:.1f}", 20, 76, 12, (0.6, 0.9, 0.75, 0.9))
            mp = p.map_pos
            district = W.district_at(mp[0], mp[1])
            names = {"downtown": "伊甸路·市中心", "midtown": "伊吾市术枯区", "suburb": "湖畔住宅区",
                     "university": "雨特萨大学城", "scenic": "北海道景区", "outskirts": "城郊"}
            ui.text(f"{names.get(district, '伊吾市术枯区')}  ({mp[0]:.0f}, {mp[1]:.0f})", 18, h - 30, 12,
                    (0.85, 0.88, 0.95, 0.55))
            self.draw_hotbar(ui, w, h)
            self.draw_minimap(ui, w, h)
            if not self.house_owned:
                hx = w - 208 - 16
                ui.panel(hx, 306, 208, 40, (0.02, 0.03, 0.05, 0.72), 8)
                ui.text("购房 $100 · 东河小区南门", hx + 10, 312, 10, (0.95, 0.80, 0.95, 0.95), shadow=False)
                ui.text("或 东河物业（伊甸路北侧）", hx + 10, 328, 10, (0.80, 0.72, 0.88, 0.9), shadow=False)
        else:
            ui.text(f"ARICA KINGDOM  {config.GAME_VERSION}", 18, h - 30, 12, (0.85, 0.88, 0.95, 0.55))
            ui.text("© 2026 XRing Studios", w - 18, h - 30, 12, (0.85, 0.88, 0.95, 0.55), align="right")
        if self.toast_timer > 0:
            tw = ui.measure(self.toast, 15)
            ui.panel(w // 2 - tw / 2 - 16, 150, tw + 32, 34, (0.05, 0.07, 0.10, 0.88), 9)
            ui.text(self.toast, w // 2, 159, 15, (0.95, 0.95, 1.0, 1.0), align="center", shadow=False)
            self.toast_timer -= frametime
        if self.help:
            self.draw_help()
        if self.debug_ui:
            ui.text(f"实测={self._probe_ms:.1f} m/s  speed={getattr(self.player,'vehicle_speed',0):.1f} m/s  vehicle={self.vehicle.get('name') if self.vehicle else '-'}  riding={getattr(self,'riding',False)}",
                    20, h - 226, 11, (0.6, 1.0, 0.7, 0.95), shadow=False)
            px, py = int(self.fly_pos[0] / W.S), int(self.fly_pos[2] / W.S)
            ui.text(f"pos {px},{py}  chunks {len(self.visible_chunks)}  mode {self.mode}  dlc {len(self.owned_dlc)}",
                    18, h - 52, 12, (1, 1, 1, 0.8))

    def draw_login(self):
        ui = self.ui
        w, h = ui.w, ui.h
        ui.rect(0, 0, w, h, (0.01, 0.02, 0.04, 0.62))
        pw, ph = 620, 430
        px, py = w / 2 - pw / 2, h / 2 - ph / 2
        ui.panel(px, py, pw, ph, (0.035, 0.045, 0.065, 0.97), 18)
        ui.rect(px, py, pw, 3, (0.35, 0.62, 0.95, 0.9), 1)
        ui.text("ARICA KINGDOM", px + 40, py + 30, 26, (1.0, 0.94, 0.8, 1.0), bold=True, shadow=False)
        ui.text("登录 Vitual XRing 账号后开始游戏，存档将绑定到你的账号", px + 40, py + 72, 13,
                (0.72, 0.80, 0.92, 1.0), shadow=False)
        # account field
        for i, (key, label) in enumerate((("user", "VTX 登录名"), ("pass", "密码"))):
            fy = py + 120 + i * 84
            active = self.login["field"] == key
            ui.rect(px + 40, fy, pw - 80, 58, (0.06, 0.08, 0.12, 0.95), 8)
            if active:
                ui.rect(px + 40, fy, 3, 58, (0.40, 0.75, 1.0, 1.0), 1)
            ui.text(label, px + 56, fy + 8, 11, (0.6, 0.68, 0.8, 0.95), shadow=False)
            raw = self.login[key]
            shown = ("*" * len(raw)) if key == "pass" else raw
            if active and int(time.time() * 2) % 2 == 0:
                shown += "|"
            ui.text(shown or " ", px + 56, fy + 24, 18,
                    (0.95, 0.97, 1.0, 1.0) if raw else (0.45, 0.5, 0.58, 1.0), shadow=False)
        # status
        if self.login["busy"]:
            ui.text("正在连接 Vitual XRing…", px + 40, py + 300, 14, (0.55, 0.8, 1.0, 1.0), shadow=False)
        elif self.login["error"]:
            ui.text(self.login["error"], px + 40, py + 300, 13, (1.0, 0.5, 0.45, 1.0), shadow=False)
        else:
            ui.text("没有账号？请先在 Vitual XRing 网站注册", px + 40, py + 300, 12,
                    (0.6, 0.68, 0.8, 0.9), shadow=False)
        ui.rect(px + 40, py + ph - 118, 240, 40, (0.10, 0.16, 0.24, 0.95), 8)
        ui.text("游客模式（无需登录）", px + 56, py + ph - 108, 14, (0.8, 0.9, 1.0, 0.95), shadow=False)
        ui.text("Enter 登录   Tab 切换输入框   F9/点击游客模式   Esc 退出", px + 40, py + ph - 34, 12,
                (0.55, 0.62, 0.74, 0.9), shadow=False)

    def _open_map(self):
        if self.state != "play":
            return
        self._map_prev_mouse = self.show_mouse
        self.show_mouse = True
        self._apply_mouse_mode()
        self.vtx_balance = None
        self._balance_result = None
        self._balance_running = False
        self._topup_pending = None
        self._topup_checked = 0.0
        self.search_active = False
        self.search_text = ""
        self.search_results = []
        self.taxi_dest = None
        self.guest = False
        self.taxi_ride = None
        self.map_zoom = 1.0
        self.map_center = [0.0, 0.0]
        self.state = "worldmap"

    def _close_map(self):
        self.show_mouse = self._map_prev_mouse
        self._apply_mouse_mode()
        self.state = "play"

    def draw_worldmap(self, ui, w, h):
        ui.rect(0, 0, w, h, (0.010, 0.014, 0.024, 1.0))
        if self.mode == "interior" and getattr(self.interior, "kind", "") == "district":
            self._draw_district_map(ui, w, h)
            return
        _map_title = getattr(self, "interior_title", "") if self.mode == "interior" else "伊吾市术枯区"
        ui.text((_map_title or "伊吾市术枯区") + " · 全图", 56, 30, 24, (1.0, 0.93, 0.72, 1.0), bold=True, shadow=False)
        ui.text("154 km² · 北向上 · 滚轮缩放 · 左键拖动", w - 56, 34, 12, (0.65, 0.74, 0.88, 0.95),
                align="right", shadow=False)
        ui.text(f"缩放 {self.map_zoom:.2f}×   P / Esc 关闭", w - 56, 54, 11,
                (0.55, 0.64, 0.78, 0.9), align="right", shadow=False)

        HALF = W.MAP_EXTENT * W.S / max(0.4, min(12.0, self.map_zoom))
        cx, cz = self.map_center
        mx, my, size = 56.0, 96.0, 556.0
        ix, iy, isize = 648.0, 96.0, 384.0
        for (ox, oy, s) in ((mx, my, size), (ix, iy, isize)):
            ui.rect(ox, oy, s, s, (0.028, 0.045, 0.075, 0.98), 10)
            ui.rect(ox, oy, s, 2, (0.30, 0.55, 0.85, 0.85), 1)
        ui.text("市中心放大 · ±900 m", ix + 12, iy + 10, 12, (0.70, 0.80, 0.95, 0.95), shadow=False)
        ui.text("废品回收点遍布城区（橙色）", ix + 12, iy + 28, 10, (0.95, 0.72, 0.40, 0.95), shadow=False)

        def project(wx, wz, ox, oy, s, half, ccx, ccz):
            return (ox + s * 0.5 + (wx - ccx) * s / (2 * half),
                    oy + s * 0.5 - (wz - ccz) * s / (2 * half))

        def paint(ox, oy, s, half, detail, ccx=0.0, ccz=0.0):
            rect = (ox + 2, oy + 2, ox + s - 2, oy + s - 2)

            def seg(x0, y0, x1, y1, thick, color):
                t0, t1 = 0.0, 1.0
                dx, dy = x1 - x0, y1 - y0
                for p, q in ((-dx, x0 - rect[0]), (dx, rect[2] - x0),
                             (-dy, y0 - rect[1]), (dy, rect[3] - y0)):
                    if abs(p) < 1e-9:
                        if q < 0:
                            return
                    else:
                        t = q / p
                        if p < 0:
                            t0 = max(t0, t)
                        else:
                            t1 = min(t1, t)
                        if t0 > t1:
                            return
                ui.line(x0 + t0 * dx, y0 + t0 * dy, x0 + t1 * dx, y0 + t1 * dy, thick, color)

            def ts(wx, wz):
                return project(wx, wz, ox, oy, s, half, ccx, ccz)

            g = -half
            step = 2000.0 if detail else 250.0
            while g <= half:
                a, b = ts(g + ccx, -half + ccz), ts(g + ccx, half + ccz)
                seg(a[0], a[1], b[0], b[1], 1, (0.14, 0.20, 0.30, 0.6))
                a, b = ts(-half + ccx, g + ccz), ts(half + ccx, g + ccz)
                seg(a[0], a[1], b[0], b[1], 1, (0.14, 0.20, 0.30, 0.6))
                g += step
            for road in W.ROADS:
                if road.axis == "x":
                    a = ts(W.W(road.a), W.W(road.coord)); b = ts(W.W(road.b), W.W(road.coord))
                else:
                    a = ts(W.W(road.coord), W.W(road.a)); b = ts(W.W(road.coord), W.W(road.b))
                seg(a[0], a[1], b[0], b[1], 2.0 if detail else 3.2, (0.60, 0.65, 0.72, 0.92))
            for road in getattr(W, "ACCESS_ROADS", ()):
                if road["axis"] == "x":
                    a = ts(W.W(road["a"]), W.W(road["coord"])); b = ts(W.W(road["b"]), W.W(road["coord"]))
                else:
                    a = ts(W.W(road["coord"]), W.W(road["a"])); b = ts(W.W(road["coord"]), W.W(road["b"]))
                seg(a[0], a[1], b[0], b[1], 1.4, (0.40, 0.45, 0.52, 0.85))
            pts = [ts(W.W(x), W.W(z)) for (x, z) in W.LINE1_TRACK]
            for i in range(len(pts) - 1):
                seg(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 2.2, (0.32, 0.60, 1.0, 0.95))
            for st in W.LINE1_STATIONS:
                sx, sy = ts(W.W(st.x), W.W(st.z))
                if not (rect[0] <= sx <= rect[2] and rect[1] <= sy <= rect[3]):
                    continue
                col = (0.35, 1.0, 0.55, 1.0)
                if st.name in W.TRANSFER_LINES:
                    ui.rect(sx - 7, sy - 7, 14, 14, (1.0, 0.85, 0.30, 0.9), 7)
                ui.rect(sx - 4, sy - 4, 8, 8, col, 4)
            colors = {
                "shop": (1.0, 0.84, 0.32), "metro_entrance": (0.35, 0.65, 1.0),
                "bike": (0.35, 0.95, 0.85), "recycle": (1.0, 0.62, 0.15), "bus_stop": (1.0, 0.85, 0.25),
                "office": (0.95, 0.55, 0.75), "compound": (0.95, 0.55, 0.75),
                "park": (0.45, 0.9, 0.5), "university": (0.75, 0.78, 1.0),
                "school": (0.75, 0.78, 1.0), "plaza": (0.95, 0.7, 0.4),
                "scenic": (0.45, 0.85, 0.45), "recruitment": (1.0, 0.6, 0.3),
                "construction": (0.9, 0.55, 0.2), "vehicle": (0.95, 0.40, 0.30), "vehicle_charge": (0.25, 0.95, 0.55),
            }
            for poi in W.POIS:
                sx, sy = ts(W.W(poi.x), W.W(poi.z))
                if not (rect[0] <= sx <= rect[2] and rect[1] <= sy <= rect[3]):
                    continue
                col = colors.get(poi.kind, (0.8, 0.8, 0.85))
                d = 3.4 if poi.kind in ("recycle", "vehicle", "metro_entrance") else 2.0
                ui.rect(sx - d * 0.5, sy - d * 0.5, d, d, (*col, 1.0), d * 0.5)
            if True:
                _labels = []
                for poi in W.POIS:
                    sx0, sy0 = ts(W.W(poi.x), W.W(poi.z))
                    if not (rect[0] + 6 <= sx0 <= rect[2] - 6 and rect[1] + 6 <= sy0 <= rect[3] - 6):
                        continue
                    _labels.append((sx0, sy0, poi.name))
                _labels.sort(key=lambda q: (q[0] - ox - s * 0.5) ** 2 + (q[1] - oy - s * 0.5) ** 2)
                _grid = set()
                for sx0, sy0, nm in _labels[:180]:
                    gx, gy = int(sx0 // 34), int(sy0 // 14)
                    if (gx, gy) in _grid:
                        continue
                    _grid.add((gx, gy))
                    ui.text(nm, sx0 + 5, sy0 - 4, 8, (0.85, 0.90, 1.0, 0.85), shadow=False)
            px_, pz_ = self.player.pos[0], self.player.pos[2]
            sx, sy = ts(px_, pz_)
            ui.rect(sx - 6, sy - 6, 12, 12, (1.0, 1.0, 1.0, 0.9), 6)
            ui.rect(sx - 4, sy - 4, 8, 8, (1.0, 0.22, 0.22, 1.0), 4)

        paint(mx, my, size, HALF, True, cx, cz)
        paint(ix, iy, isize, 900.0, False)

        bar = size / (2 * HALF) * 1000.0
        ui.rect(mx + 14, my + size - 24, bar, 3, (0.85, 0.9, 1.0, 0.95), 1)
        ui.text("1 km", mx + 14 + bar + 8, my + size - 32, 10, (0.85, 0.9, 1.0, 0.9), shadow=False)
        ui.text("滚轮缩放 · 拖动平移", mx + size - 14, my + size - 32, 10,
                (0.7, 0.78, 0.9, 0.95), align="right", shadow=False)
        lx, ly = w - 300, max(300, h - 240)
        ui.panel(lx - 10, ly - 10, 260, 190, (0.02, 0.03, 0.05, 0.92), 8)
        ui.text("图例", lx, ly, 12, (0.8, 0.88, 1.0, 1.0), bold=True, shadow=False)
        legend = [
            ((1.0, 0.84, 0.32), "商店 / 餐饮"),
            ((0.35, 0.65, 1.0), "地铁出入口"),
            ((1.0, 0.62, 0.15), "废品回收点 / 站"),
            ((0.95, 0.40, 0.30), "机动车店"),
            ((0.35, 0.95, 0.85), "共享单车"),
            ((0.45, 0.9, 0.5), "公园 / 景区"),
            ((1.0, 0.25, 0.25), "你的位置"),
        ]
        for i, (col, label) in enumerate(legend):
            yy = ly + 20 + i * 19
            ui.text("● " + label, lx, yy - 3, 12, (*col, 1.0), shadow=False)
        mp = self.player.map_pos
        ui.text("当前位置  x=%.0f  z=%.0f    视野中心 (%.0f, %.0f)" % (
            mp[0], mp[1], cx / W.S, cz / W.S), 56, 674, 12, (0.72, 0.82, 0.94, 0.95), shadow=False)
        ui.text("P / Esc 返回游戏", w - 56, 696, 11, (0.55, 0.64, 0.78, 0.9),
                align="right", shadow=False)

    def _draw_district_map(self, ui, w, h):
        inter = self.interior
        side = float(getattr(inter, "side", 1000.0))
        px, py = inter.spawn[0], inter.spawn[2]
        ui.text(str(getattr(inter, "title", "地区")) + " · 地区全图", 56, 30, 24,
                (1.0, 0.93, 0.72, 1.0), bold=True, shadow=False)
        pc = getattr(inter, "poi_counts", {})
        ui.text(f"小区 {pc.get('neighborhood',0)} · 学校 {pc.get('school',0)} · 商店 {pc.get('shop',0)} · 回收点 {pc.get('recycle',0)}",
                w - 56, 34, 12, (0.7, 0.8, 0.95, 0.95), align="right", shadow=False)
        mx, my, size = 56.0, 96.0, min(w - 112, h - 170)
        ui.panel(mx, my, size, size, (0.028, 0.045, 0.075, 0.98), 10)
        ui.rect(mx, my, size, 2, (0.30, 0.55, 0.85, 0.85), 1)
        half = max(1.0, side * 0.5)
        scale = (size * 0.5) / half

        def ts(wx, wz):
            return (mx + size * 0.5 + (wx - px) * scale,
                    my + size * 0.5 - (wz - py) * scale)

        for i in range(9):
            gx = mx + size * i / 8.0
            gy = my + size * i / 8.0
            ui.rect(gx, my, 1, size, (0.14, 0.20, 0.30, 0.7), 0)
            ui.rect(mx, gy, size, 1, (0.14, 0.20, 0.30, 0.7), 0)
        _pts = []
        for it in getattr(inter, "interactions", []):
            if it.get("action") == "exit":
                continue
            _pts.append(it)
        _pts.sort(key=lambda q: (q.get("x", 0) - px) ** 2 + (q.get("z", 0) - pz) ** 2 if False else 0)
        for it in _pts[:200]:
            sx, sy = ts(it.get("x", 0.0), it.get("z", 0.0))
            if mx + 2 <= sx <= mx + size - 2 and my + 2 <= sy <= my + size - 2:
                ui.rect(sx - 2, sy - 2, 4, 4, (0.95, 0.80, 0.35, 0.95), 1)
        for it in _pts[:70]:
            sx, sy = ts(it.get("x", 0.0), it.get("z", 0.0))
            if mx + 4 <= sx <= mx + size - 4 and my + 4 <= sy <= my + size - 4:
                ui.text(str(it.get("label", ""))[:12], sx + 3, sy - 3, 8,
                        (0.85, 0.90, 1.0, 0.85), shadow=False)
        psx, psy = ts(self.player.pos[0], self.player.pos[2])
        ui.rect(psx - 4, psy - 4, 8, 8, (1.0, 0.22, 0.22, 1.0), 3)
        ui.text("P / Esc 返回游戏", w - 56, h - 36, 12, (0.55, 0.64, 0.78, 0.9),
                align="right", shadow=False)

    def draw_hotbar(self, ui, w, h):
        n = config.INVENTORY_SLOTS
        size = 46
        gap = 6
        total = n * size + (n - 1) * gap
        x0 = w / 2 - total / 2
        y = h - size - 18
        ui.rect(x0 - 8, y - 7, total + 16, size + 16, (0.02, 0.03, 0.05, 0.62), 10)
        for i in range(n):
            x = x0 + i * (size + gap)
            slot = self.inventory.slots[i]
            selected = i == self.inventory.selected
            bg = (0.10, 0.18, 0.30, 0.96) if selected else (0.05, 0.06, 0.09, 0.9)
            ui.rect(x, y, size, size, bg, 7)
            if selected:
                ui.rect(x, y, size, 2, (0.40, 0.78, 1.0, 1.0), 1)
            ui.text(str(i + 1), x + 4, y + 2, 10, (0.70, 0.78, 0.9, 0.75), shadow=False)
            if slot is None:
                ui.text("·", x + size / 2, y + 16, 14, (0.30, 0.34, 0.40, 1), align="center", shadow=False)
                continue
            ui.rect(x + 7, y + 7, size - 14, 6, (*slot["color"], 1.0), 3)
            ui.text(slot["label"], x + size / 2, y + 18, 13, (0.95, 0.95, 0.9, 1), align="center",
                    shadow=False)
            ui.text(f"×{slot['count']}", x + size - 4, y + size - 14, 10, (0.85, 0.9, 0.8, 1),
                    align="right", shadow=False)

    def draw_minimap(self, ui, w, h):
        size = 208
        if self.mode == "interior" and getattr(self.interior, "kind", "") == "resort":
            mx = w - size - 16
            my = 92
            ui.panel(mx, my, size, size, (0.015, 0.02, 0.035, 0.82), 10)
            ui.text("APRICTRA 度假岛 · 酒店 50", mx + 10, my + 8, 10, (0.9, 0.95, 1.0, 0.95), shadow=False)
            px0, pz0 = self.player.pos[0], self.player.pos[2]
            for hx0, hz0 in getattr(self.interior, "hotels", []):
                ddx, ddz = hx0 - px0, hz0 - pz0
                if abs(ddx) < 700 and abs(ddz) < 700:
                    sx0 = mx + size / 2 + ddx * (size / 1400.0)
                    sy0 = my + size / 2 - ddz * (size / 1400.0)
                    ui.rect(sx0 - 2, sy0 - 2, 4, 4, (0.85, 0.55, 0.95, 0.95), 1)
            ui.rect(mx + size / 2 - 3, my + size / 2 - 3, 6, 6, (1.0, 0.25, 0.25, 1.0), 2)
            ui.text("酒店", mx + 10, my + size - 16, 9, (0.85, 0.75, 0.95, 0.9), shadow=False)
            return
        if self.mode == "interior" and getattr(self.interior, "kind", "") == "district":
            mx = w - size - 16
            my = 92
            ui.panel(mx, my, size, size, (0.015, 0.02, 0.035, 0.82), 10)
            title = getattr(self.interior, "title", "地区")
            ui.text(title, mx + 10, my + 8, 11, (0.85, 0.92, 1.0, 0.95), shadow=False)
            for i in range(7):
                gx = mx + 12 + i * (size - 24) / 6
                gy = my + 32 + i * (size - 46) / 6
                ui.rect(gx, my + 30, 1, size - 44, (0.2, 0.28, 0.4, 0.6), 0)
                ui.rect(mx + 10, gy, size - 20, 1, (0.2, 0.28, 0.4, 0.6), 0)
            ui.rect(mx + size / 2 - 4, my + size / 2 - 4, 8, 8, (1.0, 0.25, 0.25, 1.0), 3)
            _pp = getattr(self.interior, "interactions", []) or []
            _side = getattr(self.interior, "side", 1000.0)
            _ps = (size / 2 - 8) / max(1.0, _side * 0.5)
            _near = []
            for _pt in _pp:
                _px, _pz = _pt.get("x", 0.0), _pt.get("z", 0.0)
                _dd = math.hypot(_px - p.pos[0], _pz - p.pos[2])
                _near.append((_dd, _pt))
            _near.sort(key=lambda t: t[0])
            for _dd, _pt in _near[:14]:
                _sx = mx + size / 2 + (_pt.get("x", 0.0) - p.pos[0]) * _ps
                _sy = my + size / 2 - (_pt.get("z", 0.0) - p.pos[2]) * _ps
                if mx + 4 < _sx < mx + size - 4 and my + 16 < _sy < my + size - 18:
                    ui.rect(_sx - 1.5, _sy - 1.5, 3, 3, (0.95, 0.80, 0.35, 0.9), 1)
                    ui.text(str(_pt.get("label", ""))[:10], _sx + 3, _sy - 3, 7, (0.85, 0.9, 1.0, 0.85), shadow=False)
            ui.text("地区地图", mx + 10, my + size - 16, 9, (0.7, 0.8, 0.95, 0.85), shadow=False)
            return
        mx = w - size - 16
        my = 92
        ui.panel(mx, my, size, size, (0.015, 0.02, 0.035, 0.78), 10)
        ui.rect(mx, my, size, 2, (0.30, 0.55, 0.85, 0.8), 1)
        px, pz = self.player.pos[0], self.player.pos[2]
        cx, cy = mx + size / 2, my + size / 2
        radius_m = 220.0
        scale = (size / 2 - 6) / radius_m
        inner = 5

        def hline(zw, a, b, thick, color):
            dz = zw - pz
            if abs(dz) > radius_m:
                return
            sy = cy - dz * scale
            xa = max(cx + (a - px) * scale, mx + inner)
            xb = min(cx + (b - px) * scale, mx + size - inner)
            if xb > xa:
                ui.rect(xa, sy - thick / 2, xb - xa, max(2.0, thick), color, 0)

        def vline(xw, a, b, thick, color):
            dx = xw - px
            if abs(dx) > radius_m:
                return
            sx = cx + dx * scale
            ya = cy - (a - pz) * scale
            yb = cy - (b - pz) * scale
            y0, y1 = min(ya, yb), max(ya, yb)
            y0 = max(y0, my + inner)
            y1 = min(y1, my + size - inner)
            if y1 > y0:
                ui.rect(sx - thick / 2, y0, max(2.0, thick), y1 - y0, color, 0)

        road_col = (0.55, 0.58, 0.62, 0.85)
        for road in W.ROADS:
            thick = max(2.0, W.W(road.width) * scale)
            if road.axis == "x":
                hline(W.W(road.coord), W.W(road.a), W.W(road.b), thick, road_col)
            else:
                vline(W.W(road.coord), W.W(road.a), W.W(road.b), thick, road_col)
        for road in getattr(W, "ACCESS_ROADS", ()):
            thick = max(1.5, W.W(road["width"]) * scale * 0.8)
            if road["axis"] == "x":
                hline(W.W(road["coord"]), W.W(road["a"]), W.W(road["b"]), thick, (0.40, 0.44, 0.48, 0.8))
            else:
                vline(W.W(road["coord"]), W.W(road["a"]), W.W(road["b"]), thick, (0.40, 0.44, 0.48, 0.8))

        colors = {
            "shop": (1.0, 0.84, 0.32), "metro_entrance": (0.35, 0.65, 1.0),
            "bike": (0.35, 0.95, 0.85), "recycle": (1.0, 0.62, 0.15), "bus_stop": (1.0, 0.85, 0.25),
            "office": (0.95, 0.55, 0.75), "compound": (0.95, 0.55, 0.75),
            "park": (0.45, 0.9, 0.5), "university": (0.75, 0.75, 1.0),
            "school": (0.75, 0.75, 1.0), "plaza": (0.95, 0.7, 0.4),
            "scenic": (0.45, 0.85, 0.45), "recruitment": (1.0, 0.6, 0.3),
            "construction": (0.9, 0.55, 0.2),
        }
        for poi in W.POIS:
            wx_, wz_ = W.W(poi.x), W.W(poi.z)
            dx, dz = wx_ - px, wz_ - pz
            col = colors.get(poi.kind, (0.8, 0.8, 0.85))
            if math.hypot(dx, dz) <= radius_m:
                sx = cx + dx * scale
                sy = cy - dz * scale
                d = 4 if poi.kind == "recycle" else 3
                ui.rect(sx - d / 2, sy - d / 2, d, d, (*col, 1.0), 1.5 if d > 3 else 0)
            elif poi.kind == "recycle":
                # clamp the recycling station marker to the map border
                ang = math.atan2(dz, dx)
                r = size / 2 - 10
                sx = cx + math.cos(ang) * r
                sy = cy - math.sin(ang) * r
                ui.rect(sx - 2, sy - 2, 4, 4, (*col, 0.85), 1)

        for (uid, bx, bz) in self.bottles.visible[:60]:
            dx, dz = bx - px, bz - pz
            if math.hypot(dx, dz) <= radius_m:
                ui.rect(cx + dx * scale - 1, cy - dz * scale - 1, 2, 2, (0.95, 0.75, 0.25, 0.8), 0)

        # metro tracks of every line
        for _ln, _info in W.ALL_LINES.items():
            _raw = _info.get("track") or []
            if _raw and not isinstance(_raw[0], (list, tuple)):
                _track = [(_raw[_i], _raw[_i + 1]) for _i in range(0, len(_raw) - 1, 2)]
            else:
                _track = _raw
            for _i in range(len(_track) - 1):
                x1, z1 = W.W(_track[_i][0]), W.W(_track[_i][1])
                x2, z2 = W.W(_track[_i + 1][0]), W.W(_track[_i + 1][1])
                xa, ya = cx + (x1 - px) * scale, cy - (z1 - pz) * scale
                xb, yb = cx + (x2 - px) * scale, cy - (z2 - pz) * scale
                x0, y0, x3, y3 = mx + 5, my + 5, mx + size - 5, my + size - 5
                t0, t1 = 0.0, 1.0
                dx, dy = xb - xa, yb - ya
                ok = True
                for pp, qq in ((-dx, xa - x0), (dx, x3 - xa), (-dy, ya - y0), (dy, y3 - ya)):
                    if abs(pp) < 1e-9:
                        if qq < 0:
                            ok = False
                            break
                    else:
                        t = qq / pp
                        if pp < 0:
                            t0 = max(t0, t)
                        else:
                            t1 = min(t1, t)
                        if t0 > t1:
                            ok = False
                            break
                if ok:
                    ui.line(xa + t0 * dx, ya + t0 * dy, xa + t1 * dx, ya + t1 * dy,
                            1.5, (0.35, 0.62, 1.0, 0.5))

        # names of nearby places
        _near = []
        for _poi in W.POIS:
            _wx, _wz = W.W(_poi.x), W.W(_poi.z)
            _d = math.hypot(_wx - px, _wz - pz)
            if _d < radius_m:
                _near.append((_d, _poi))
        _near.sort(key=lambda t: t[0])
        for _d, _poi in _near[:22]:
            _sx = cx + (W.W(_poi.x) - px) * scale
            _sy = cy - (W.W(_poi.z) - pz) * scale
            if mx + 4 < _sx < mx + size - 4 and my + 4 < _sy < my + size - 4:
                ui.text(_poi.name, _sx + 3, _sy - 4, 7, (0.85, 0.9, 1.0, 0.8), shadow=False)

        # player arrow (dot + heading tick)
        ui.rect(cx - 4, cy - 4, 8, 8, (1.0, 0.25, 0.25, 1.0), 3)
        hx = cx + math.sin(self.player.cam_yaw) * 11
        hy = cy - math.cos(self.player.cam_yaw) * 11
        ui.rect(hx - 1.5, hy - 1.5, 3, 3, (1.0, 0.9, 0.6, 1.0), 1)

        ui.text("N", cx, my + 3, 11, (0.85, 0.9, 1.0, 0.9), align="center", shadow=False)
        ui.text("小地图 · P", mx + 8, my + size - 18, 11, (0.72, 0.80, 0.92, 0.9), shadow=False)
        ui.text("220m", mx + size - 8, my + size - 18, 10, (0.6, 0.68, 0.8, 0.8), align="right", shadow=False)

    def draw_help(self):
        ui = self.ui
        w, h = ui.w, ui.h
        lines = [
            "Arica Kingdom 操作说明",
            "WASD 移动 · 鼠标 视角 · 双击 W / 按住 Ctrl 助跑（Shift 也行） · Space 跳跃",
            "E 互动 / 捡瓶子 · 1-9 物品栏 · P 全图 · F1 帮助",
            "F2 切换画质 · F4 DLC 商店 · F5 保存 · Esc 暂停",
            "F11 全屏 / 最大化 · F10 显示/隐藏鼠标（默认隐藏）",
            "窗口任意缩放和 4K 分辨率都自动适配",
            "地铁：售票机买票 → 过闸 → 楼梯下站台 → 车门开启时上车",
            "大街 60% 的刷新点有空瓶子，每 10 km 一座废品回收站（$1/个）",
        ]
        ui.panel(w // 2 - 310, h // 2 - 130, 620, 240, (0.02, 0.03, 0.05, 0.9), 14)
        for i, line in enumerate(lines):
            ui.text(line, w // 2 - 286, h // 2 - 104 + i * 34, 15 if i else 19,
                    (1, 0.92, 0.7, 1) if i == 0 else (0.85, 0.9, 0.98, 1), bold=(i == 0), shadow=False)

    def save_shot(self):
        fw, fh = self._fb_size()
        data = self.ctx.screen.read(viewport=(0, 0, fw, fh), components=3, alignment=1)
        from PIL import Image
        img = Image.frombytes("RGB", (fw, fh), data)
        img = img.transpose(Image.FLIP_TOP_BOTTOM)
        path = CLI["shot"]
        os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
        img.save(path)
        print("saved", path)


def run():
    argv = sys.argv
    sys.argv = [argv[0], "--backend", "pyglet"]
    try:
        mglw.run_window_config(GameApp, args=None)
    finally:
        sys.argv = argv
