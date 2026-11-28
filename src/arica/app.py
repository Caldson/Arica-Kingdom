"""Game application: window, world streaming, player, interiors, metro, HUD and screens."""
from __future__ import annotations

import json
import math
import os
import sys
import time

import moderngl
import moderngl_window as mglw
import numpy as np

from . import config
from . import interiors
from . import metro as metro_mod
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
        self.gfx = Gfx(self.ctx, self.wnd.width, self.wnd.height)
        self.ui = UIRenderer(self.gfx)
        self.clock = systems.Clock()
        self.weather = systems.Weather()
        self.weather.start()
        self.city = City(self.gfx)
        self.camera = Camera(self.wnd.width, self.wnd.height)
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
        self.nearby = None
        self.prompt = ""
        self.toast = ""
        self.toast_timer = 0.0
        self.help = False
        self.screens = ui.Screens()
        self.metro = metro_mod.Metro(self.clock)
        self.mode = "city"
        self.interior = None
        self.interior_title = ""
        self.return_pos = None
        self.return_yaw = 0.0
        self.current_station = None
        self.train_ride = None
        self.fade = 0.0
        self.playing = bool(CLI["play"])
        self.started = False
        self.state = "play" if self.playing else "title"
        self.frame_timer = 0.0
        self.saved_notice = 0.0
        self._load_entitlements()
        self._load_save()
        if self.playing:
            self._setup_player_from_cli()
        else:
            self._setup_camera_from_cli()
        if not CLI["shot"]:
            try:
                self.wnd.mouse_exclusivity = True
            except Exception:
                pass
        if not self.playing and not CLI["shot"]:
            self.screens.open(ui.title_screen(self))
        if CLI.get("enter"):
            self._debug_enter(CLI["enter"])
        if CLI.get("screen"):
            self._debug_screen(CLI["screen"])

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
        return os.path.join(_appdata_dir(), "save.json")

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

    def _load_save(self):
        if CLI["shot"] or CLI["play"]:
            return
        path = self._save_path()
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.money = float(data.get("money", self.money))
            self.hp = float(data.get("hp", self.hp))
            self.hunger = float(data.get("hunger", self.hunger))
            self.house_owned = bool(data.get("house", False))
            self.owned_dlc.update(data.get("dlc", []))
            pos = data.get("pos")
            if pos:
                self.player.pos = np.array([W.W(pos[0]), 0.0, W.W(pos[1])], F32)
            self.state = "title"
        except Exception:
            pass

    def _write_save(self):
        data = {
            "version": config.GAME_VERSION,
            "money": round(self.player.money, 2),
            "hp": round(self.player.hp, 2),
            "hunger": round(self.player.hunger, 2),
            "house": self.house_owned,
            "dlc": sorted(self.owned_dlc),
            "pos": [round(self.player.pos[0] / W.S, 2), round(self.player.pos[2] / W.S, 2)],
        }
        try:
            with open(self._save_path(), "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self.toast = "已保存"
            self.toast_timer = 2.0
        except Exception as e:
            self.toast = f"保存失败：{e}"
            self.toast_timer = 3.0

    # ------------------------------------------------------------------ input
    def on_key_event(self, key, action, modifiers):
        K = self.wnd.keys
        if action == K.ACTION_PRESS:
            self.keys.add(key)
            self._on_press(key)
        elif action == K.ACTION_RELEASE:
            self.keys.discard(key)

    def _on_press(self, key):
        K = self.wnd.keys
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
                self.screens.open(ui.pause_screen(self))
                self.state = "pause"
            elif self.state == "pause":
                self.screens.close()
                self.state = "play"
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
                self.screens.open(ui.dlc_screen(self))
                self.state = "dlc"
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
        elif key == K.E and self.state == "play":
            self.interact()
        elif key in (K.NUMBER_1, K.NUMBER_2, K.NUMBER_3, K.NUMBER_4):
            # quick quality shortcuts
            name = {K.NUMBER_1: "low", K.NUMBER_2: "medium", K.NUMBER_3: "high"}.get(key)
            if name:
                self.apply_preset(name)
                self.toast = f"画质：{config.QUALITY[name]['label']}"
                self.toast_timer = 1.6

    def _set_mouse(self, exclusive):
        try:
            self.wnd.mouse_exclusivity = bool(exclusive)
        except Exception:
            pass

    def on_mouse_position_event(self, x, y, dx, dy):
        if CLI["shot"] or self.state != "play" or self.screens.is_open():
            return
        self.player.cam_yaw -= dx * 0.0032
        self.player.cam_pitch = clamp(self.player.cam_pitch - dy * 0.0028, -1.15, 0.7)

    def on_mouse_press_event(self, x, y, button):
        if self.screens.is_open():
            idx = self.screens.click(x, y)
            if idx is not None:
                self._activate_screen()

    def on_resize(self, width, height):
        self.gfx.resize(width, height)
        self.ui.resize(width, height)
        self.camera.width = width
        self.camera.height = height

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
        s = self.screens.screen
        self.screens.close()
        if self.state in ("pause", "dlc", "shop", "job", "property", "ticket", "map"):
            self.state = "play"
        elif self.state == "title":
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
        elif action == "buy_ticket":
            if self.player.money >= metro_mod.FARE:
                self.player.money -= metro_mod.FARE
                self.money = self.player.money
                self.ticket = True
                self.toast = "购票成功 · 请通过闸机前往站台"
                self.toast_timer = 2.5
            else:
                self.toast = "余额不足"
                self.toast_timer = 1.6
            self._close_screen()
        elif action == "metro_map":
            self.screens.open(ui.map_screen(self))

    def _buy_good(self, good):
        name, price, hunger, kind = good
        p = self.player
        if p.money < price:
            self.toast = "钱不够"
            self.toast_timer = 1.5
            return
        p.money -= price
        self.money = p.money
        if kind == "food":
            p.hunger = min(100.0, p.hunger + hunger)
            self.toast = f"吃下了{name} · 饱食 +{hunger}"
        elif kind == "drink":
            p.hunger = min(100.0, p.hunger + max(2, hunger // 2))
            self.toast = f"喝下了{name}"
        elif kind == "heal40":
            p.hp = min(100.0, p.hp + 40)
            self.toast = f"使用了{name} · HP +40"
        elif kind == "heal15":
            p.hp = min(100.0, p.hp + 15)
            self.toast = f"使用了{name} · HP +15"
        elif kind == "speed":
            p.speed_run = min(8.0, p.speed_run + 0.4)
            self.toast = f"穿上了{name} · 奔跑更快了"
        else:
            self.toast = f"买下了{name}"
        self.toast_timer = 2.0

    def _buy_house(self):
        if self.house_owned:
            return
        if self.player.money >= config.HOUSE_PRICE:
            self.player.money -= config.HOUSE_PRICE
            self.money = self.player.money
            self.house_owned = True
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

    def _buy_dlc(self, key):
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

    def _grant_dlc(self, key):
        keys = [key]
        bundle = config.DLC.get(key, {}).get("bundle")
        if bundle:
            keys.extend(bundle)
        self.owned_dlc.update(keys)
        self._save_entitlements()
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
            api.pay(price, "Arica Kingdom", desc, password=pw)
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
    def update_play(self, dt):
        p = self.player
        K = self.wnd.keys
        fwd = (1.0 if K.W in self.keys else 0.0) - (1.0 if K.S in self.keys else 0.0)
        strafe = (1.0 if K.D in self.keys else 0.0) - (1.0 if K.A in self.keys else 0.0)
        sprint = K.LEFT_SHIFT in self.keys
        jump = K.SPACE in self.keys
        colliders = self.colliders_at(p.pos)
        if self.state == "play" and not self.screens.is_open():
            move_player(p, dt, fwd, strafe, sprint, jump, colliders)
            p.hunger = max(0.0, p.hunger - dt * 100.0 / (8 * 3600.0))
            if p.hunger <= 0:
                p.hp = max(0.0, p.hp - dt * 2.0)
            elif p.hunger > 35 and p.hp < 100:
                p.hp = min(100.0, p.hp + dt * 0.4)
            self.hp, self.hunger, self.money = p.hp, p.hunger, p.money
        if self.job:
            self.job["left"] -= dt
            if self.job["left"] <= 0:
                self._finish_job()
        if self.bike:
            self.bike["time"] += dt
        self.metro.tick(dt)
        if self.train_ride is not None:
            self.train_ride["left"] -= dt
            if self.train_ride["left"] <= 0:
                self._arrive_train()
        if self.mode == "city":
            self.npcs.update(dt, p, colliders, self.npc_radius, self.city, self.clock,
                             target=getattr(self, "npc_count", None))
            self.tpcam.update(p, colliders, dt)
        else:
            self.tpcam.update(p, colliders, min(dt, 0.05))
        self.fly_pos = p.pos.copy()
        if self.mode == "city":
            self.find_interaction(colliders)
        else:
            self.find_interior_interaction()

    def find_interaction(self, colliders):
        p = self.player
        best = None
        best_d = 5.2
        facing = np.array([math.sin(p.cam_yaw), math.cos(p.cam_yaw)], F32)
        for poi in W.POIS:
            dx = W.W(poi.x) - p.pos[0]
            dz = W.W(poi.z) - p.pos[2]
            d = math.hypot(dx, dz)
            if d < best_d and d > 0.01:
                dot = (dx * facing[0] + dz * facing[1]) / d
                if dot > 0.2:
                    best = poi
                    best_d = d
        self.nearby = best
        if best is None:
            self.prompt = ""
            return
        k = best.kind
        labels = {
            "shop": f"[E] 进入 {best.name}",
            "metro_entrance": f"[E] 进入 {best.data.get('station', '')}",
            "bike": "[E] 租用共享单车 · 1.5$/分钟",
            "office": "[E] 东河物业 · 购房 $100",
            "compound": f"[E] {best.name}",
            "recruitment": "[E] 超市宣传员招募 · 5$/5分钟",
            "construction": f"[E] {best.name} · 施工告示",
            "park": f"[E] {best.name}",
            "plaza": f"[E] {best.name}",
            "scenic": f"[E] {best.name}",
            "university": f"[E] {best.name}",
            "school": f"[E] {best.name}",
        }
        self.prompt = labels.get(k, f"[E] {best.name}")

    def find_interior_interaction(self):
        if self.interior is None:
            self.prompt = ""
            return
        p = self.player
        it = self.interior.nearest(p.pos)
        self.nearby_interior = it
        self.prompt = f"[E] {it['label']}" if it else ""

    def interact(self):
        if self.mode == "interior":
            self._interact_interior()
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
            if poi.name == "东河小区" and self.house_owned:
                self._enter_home()
            elif poi.name == "东河小区":
                self.screens.open(ui.property_screen(self))
                self.state = "property"
            else:
                self.toast = f"{poi.name} · 住宅区"
                self.toast_timer = 2.0
        elif kind == "recruitment":
            self.screens.open(ui.job_screen(self, poi))
            self.state = "job"
        elif kind == "construction":
            self.toast = f"{poi.name}：围栏施工中，暂缓开通"
            self.toast_timer = 3.0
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
            self.toast = "查尔特广场 · 五区商业中心"
            self.toast_timer = 2.0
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
    def _enter_shop(self, poi):
        shop = poi.data["shop"]
        self._save_return()
        self.interior = interiors.build_shop_scene(self.gfx, shop)
        self._enter_room(self.interior, f"{shop.name}")
        self.toast = f"进入 {shop.name}"
        self.toast_timer = 2.0

    def _enter_station(self, poi):
        station = poi.data.get("station", "三奇站")
        self._save_return()
        self.current_station = station
        self._enter_room(interiors.build_station_hall(self.gfx, station), f"{station} · 站厅")
        self.toast = f"{station} · 1号线"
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

    def _exit_room(self):
        if self.mode == "interior" and self.interior is not None and getattr(self.interior, "kind", "") in ("platform", "train"):
            # back to station hall
            station = self.current_station or "三奇站"
            self._enter_room(interiors.build_station_hall(self.gfx, station), f"{station} · 站厅")
            return
        if self.return_pos is not None:
            self.player.pos = self.return_pos.copy()
            self.player.yaw = self.return_yaw
        self.mode = "city"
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
            if self.ticket:
                self.toast = "请下到站台候车"
                self.toast_timer = 2.0
            else:
                self.toast = "请先在售票机买票（$1）"
                self.toast_timer = 2.2
        elif action == "metro_stairs":
            if not self.ticket:
                self.toast = "需要车票才能进站 · 请先在售票机买票"
                self.toast_timer = 2.4
                return
            station = self.current_station or "三奇站"
            self._enter_room(interiors.build_platform(self.gfx, station), f"{station} · 站台")
        elif action == "metro_map":
            self.screens.open(ui.map_screen(self))
        elif action == "metro_wait":
            self._try_board()
        elif action == "train_door":
            self.toast = "列车运行中 · 请等待到站"
            self.toast_timer = 1.5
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
        tr = self.metro.train_at(station)
        if tr is None:
            self.toast = self.metro.status_text(station)
            self.toast_timer = 2.5
            return
        if not tr.door_open:
            self.toast = "车门即将关闭"
            self.toast_timer = 1.5
            return
        dest, mins = self.metro.ride_to(station)
        if dest is None:
            self.toast = "本方向暂无可达车站"
            self.toast_timer = 2.0
            return
        self.ticket = False
        self.train_ride = {"dest": dest, "left": metro_mod.RIDE_SECONDS, "from": station, "mins": mins}
        self._enter_room(interiors.build_train(self.gfx), f"{station} → {dest} · 列车")
        self.mode = "train"
        self.toast = f"已上车 · 前往 {dest}（约{mins}分钟）"
        self.toast_timer = 3.0

    def _arrive_train(self):
        dest = self.train_ride["dest"]
        self.current_station = dest
        self._enter_room(interiors.build_platform(self.gfx, dest), f"{dest} · 站台")
        self.train_ride = None
        self.toast = f"到达 {dest}"
        self.toast_timer = 3.0

    # ------------------------------------------------------------------ render
    def on_render(self, time_s, frametime):
        dt = min(frametime, 0.1)
        if getattr(self, "_pace_start", None) is None:
            self._pace_start = time.perf_counter()
        self.gfx.time += dt
        if self.playing:
            self.update_play(dt)
        elif not CLI["shot"]:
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
                if self.preset == "high":
                    self.city.draw_far(g, self.camera)
        else:
            self.ctx.clear(0.01, 0.011, 0.015, 1.0, depth=1.0)
            g._last_cam = self.camera
            if self.interior is not None:
                self.interior.draw(self.camera)
            self._draw_interior_npcs()
        if self.playing:
            self.draw_player(dt)
        if self.mode == "city":
            self.npcs.draw(self.camera)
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
        p = self.player
        self.npcs.chars.begin()
        self.npcs.chars.add_character(p.pos[0], p.pos[1], p.pos[2], p.yaw, p.phase, p.moving,
                                      p.skin, p.shirt, p.pants, p.hair)
        self.npcs.chars.draw(self.camera)

    def update_view(self, dt):
        cam = self.camera
        cam.width, cam.height = self.wnd.width, self.wnd.height
        cam.fov = config.QUALITY[self.preset]["fov"]
        if not self.playing:
            fwd = np.array([math.sin(self.yaw) * math.cos(self.pitch), math.sin(self.pitch),
                            math.cos(self.yaw) * math.cos(self.pitch)], F32)
            cam.pos = self.fly_pos
            cam.target = self.fly_pos + fwd
            cam.update()

    # ------------------------------------------------------------------ HUD
    def draw_hud(self, frametime):
        ui = self.ui
        w, h = ui.w, ui.h
        ui.begin()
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
            if self.prompt and self.state == "play" and not self.screens.is_open():
                tw = ui.measure(self.prompt, 16)
                ui.panel(w // 2 - tw / 2 - 18, h - 168, tw + 36, 38, (0.02, 0.03, 0.05, 0.78), 10)
                ui.text(self.prompt, w // 2, h - 158, 16, (1.0, 0.95, 0.8, 1.0), align="center", shadow=False)
            if self.mode == "interior":
                ui.text(self.interior_title, 20, 56, 15, (0.95, 0.92, 0.8, 0.95))
            if self.mode == "interior" and getattr(self.interior, "kind", "") == "platform":
                station = self.current_station or "三奇站"
                ui.panel(w - 400, h - 132, 384, 60, (0.02, 0.03, 0.05, 0.7), 10)
                ui.text(self.metro.status_text(station), w - 384, h - 120, 14, (0.8, 0.9, 1.0, 1.0), shadow=False)
                ui.text("三奇站 ⇄ 伊甸路站 · 票价 $1", w - 384, h - 98, 11, (0.65, 0.72, 0.8, 0.9), shadow=False)
            if self.train_ride:
                ui.panel(w // 2 - 190, 58, 380, 46, (0.03, 0.05, 0.09, 0.8), 10)
                left = max(0, int(self.train_ride["left"] + 1))
                ui.text(f"前往 {self.train_ride['dest']} · 约 {left} 秒到站", w // 2, 70, 15,
                        (0.75, 0.9, 1.0, 1.0), align="center", shadow=False)
            if self.job:
                ui.panel(w // 2 - 150, 96, 300, 34, (0.05, 0.07, 0.10, 0.82), 8)
                left = max(0, int(self.job["left"]))
                ui.text(f"{self.job['name']}工作中 · {left // 60:02d}:{left % 60:02d}", w // 2, 105, 13,
                        (0.95, 0.9, 0.7, 1.0), align="center", shadow=False)
            if self.bike:
                mins = int(self.bike["time"] / 60.0)
                ui.text(f"共享单车 · {mins} 分钟 · ${mins * 1.5:.1f}", 20, 76, 12, (0.6, 0.9, 0.75, 0.9))
            mp = p.map_pos
            district = W.district_at(mp[0], mp[1])
            names = {"downtown": "伊甸路·市中心", "midtown": "伊吾市术枯区", "suburb": "湖畔住宅区",
                     "university": "雨特萨大学城", "scenic": "北海道景区", "outskirts": "城郊"}
            ui.text(f"{names.get(district, '伊吾市术枯区')}  ({mp[0]:.0f}, {mp[1]:.0f})", 18, h - 30, 12,
                    (0.85, 0.88, 0.95, 0.55))
        else:
            ui.text("ARICA KINGDOM  0.1.0v", 18, h - 30, 12, (0.85, 0.88, 0.95, 0.55))
        if self.toast_timer > 0:
            tw = ui.measure(self.toast, 15)
            ui.panel(w // 2 - tw / 2 - 16, 150, tw + 32, 34, (0.05, 0.07, 0.10, 0.88), 9)
            ui.text(self.toast, w // 2, 159, 15, (0.95, 0.95, 1.0, 1.0), align="center", shadow=False)
            self.toast_timer -= frametime
        if self.help:
            self.draw_help()
        if self.debug_ui:
            px, py = int(self.fly_pos[0] / W.S), int(self.fly_pos[2] / W.S)
            ui.text(f"pos {px},{py}  chunks {len(self.visible_chunks)}  mode {self.mode}  dlc {len(self.owned_dlc)}",
                    18, h - 52, 12, (1, 1, 1, 0.8))

    def draw_help(self):
        ui = self.ui
        w, h = ui.w, ui.h
        lines = [
            "Arica Kingdom 操作说明",
            "WASD 移动 · 鼠标 视角 · Shift 冲刺 · Space 跳跃",
            "E 互动（进店 / 地铁 / 租车 / 打工）· F1 帮助",
            "F2 或 1/2/3 切换画质 · F4 DLC 商店 · F5 保存 · Esc 暂停",
            "地铁：售票机买票 → 过闸 → 楼梯下站台 → 车门开启时上车",
        ]
        ui.panel(w // 2 - 310, h // 2 - 130, 620, 240, (0.02, 0.03, 0.05, 0.9), 14)
        for i, line in enumerate(lines):
            ui.text(line, w // 2 - 286, h // 2 - 104 + i * 34, 15 if i else 19,
                    (1, 0.92, 0.7, 1) if i == 0 else (0.85, 0.9, 0.98, 1), bold=(i == 0), shadow=False)

    def save_shot(self):
        data = self.ctx.screen.read(components=3, alignment=1)
        from PIL import Image
        img = Image.frombytes("RGB", (self.wnd.width, self.wnd.height), data)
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
