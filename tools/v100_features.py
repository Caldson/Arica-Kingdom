# -*- coding: utf-8 -*-
"""1.0.0 gameplay: vehicle shop, phone apps, top-up, map zoom/pan, colours."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"
UI = ROOT / "src" / "arica" / "ui.py"

# ============================ UI ============================
src = UI.read_text(encoding="utf-8")
src = src.replace('''        {"label": "DLC 商店", "action": "dlc"},''','''        {"label": "DLC 商店", "action": "dlc"},
        {"label": "充值", "sub": "$1 = 0.05 VTX · 打开 Vitual XRing 充值", "action": "topup"},''')
if "def vehicle_screen" not in src:
    src = src.replace('''def recycle_screen(app):''','''def vehicle_screen(app):
    items = []
    for name, speed, price in (
        ("自行车 · 1 m/s", 1.0, 10.0),
        ("自行车 · 2 m/s", 2.0, 20.0),
        ("电动车 · 5 m/s", 5.0, 50.0),
        ("电动车 · 10 m/s", 10.0, 100.0),
    ):
        items.append({"label": name, "sub": f"速度 {speed:.0f} m/s · 购买后按 V 骑行",
                      "price": f"${price:.2f}", "action": "buy_vehicle",
                      "vehicle": {"name": name, "speed": speed, "price": price}})
    items.append({"label": "离开", "action": "close"})
    return Screen("vehicle", "机动车店", items, footer="↑↓ 选择   Enter 购买   Esc 离开",
                  detail="买下的车会留在身上，按 V 上车/下车；骑行速度按车型生效。")


def topup_screen(app):
    items = []
    for usd in (1, 5, 10, 20, 25, 50, 100, 125, 150, 175, 200):
        items.append({"label": f"充值 ${usd}", "sub": f"到账 {usd * 0.05:.2f} VTX",
                      "price": f"{usd * 0.05:.2f} VTX", "action": "topup_amount",
                      "usd": usd})
    items.append({"label": "离开", "action": "close"})
    return Screen("topup", "充值 · Vitual XRing", items, footer="↑↓ 选择   Enter 打开充值页   Esc 离开",
                  detail="1 美元 = 0.05 VTX；选择档位后会打开 Vitual XRing 充值页完成支付。")


def phone_screen(app):
    items = [
        {"label": "电话", "sub": "拨打常用号码", "action": "phone_call"},
        {"label": "找职业", "sub": "查看可做的兼职", "action": "phone_jobs"},
        {"label": "外卖", "sub": "点外卖（需要有房）", "action": "phone_food"},
        {"label": "接外卖单", "sub": "配送 2 分钟，完成得 $6.00", "action": "phone_delivery"},
        {"label": "收起手机", "action": "close"},
    ]
    return Screen("phone", "手机", items, footer="↑↓ 选择   Enter 打开   Esc 收起",
                  detail="手机 App：电话 / 找职业 / 外卖 / 接外卖单。")


def recycle_screen(app):''')
src = src.replace('''"tool": "工具", "luxury": "奢侈品", "speed": "永久提升助跑速度",''','''"tool": "工具", "luxury": "奢侈品", "phone": "智能手机 · 按 1-9 使用打开",
                    "speed": "永久提升助跑速度",''')
UI.write_text(src, encoding="utf-8")

# ============================ APP ============================
src = APP.read_text(encoding="utf-8")

# state fields
src = src.replace('''        self.phone_owned = False''', '''        self.phone_owned = False''') if "self.phone_owned" in src else src
src = src.replace('''        self.current_line = 1''','''        self.phone_owned = False
        self.vehicle = None
        self.riding = False
        self.map_zoom = 1.0
        self.map_center = [0.0, 0.0]
        self._map_drag = None
        self._map_prev_mouse = False
        self.current_line = 1''')

# interaction label + vehicle handling
src = src.replace('''            "recycle": "[E] %s · 出售空瓶子" % best.name,''','''            "recycle": "[E] %s · 出售空瓶子" % best.name,
            "vehicle": "[E] %s · 购车" % best.name,''')
src = src.replace('''        elif kind == "recycle":
            self.screens.open(ui.recycle_screen(self))
            self.state = "recycle"''','''        elif kind == "recycle":
            self.screens.open(ui.recycle_screen(self))
            self.state = "recycle"
        elif kind == "vehicle":
            self.screens.open(ui.vehicle_screen(self))
            self.state = "vehicle"''')

# screen actions
src = src.replace('''        elif action == "buy_ticket":''','''        elif action == "topup":
            self.screens.open(ui.topup_screen(self))
            self.state = "topup"
        elif action == "topup_amount":
            self._open_topup(int(item.get("usd", 0)))
        elif action == "buy_vehicle":
            self._buy_vehicle(item["vehicle"])
        elif action == "phone_call":
            self.toast = "已拨打 110（示例通话）"
            self.toast_timer = 2.2
        elif action == "phone_jobs":
            self.screens.open(ui.job_screen(self, W.POI_BY_NAME.get("超市宣传员招募处·中央")))
            self.state = "job"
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
        elif action == "buy_ticket":''')

# vehicle/phone/help methods before _buy_dlc
src = src.replace('''    def _buy_dlc(self, key):''','''    def _buy_vehicle(self, veh):
        p = self.player
        if p.money < veh["price"]:
            self.toast = "钱不够"
            self.toast_timer = 1.6
            return
        p.money -= veh["price"]
        self.money = p.money
        self.vehicle = dict(veh)
        self.riding = True
        p.vehicle_speed = veh["speed"]
        self.toast = f"买下 {veh['name']} · 按 V 上/下车"
        self.toast_timer = 3.0
        self._write_save(silent=True)

    def _open_topup(self, usd):
        import webbrowser
        vtx = usd * 0.05
        url = f"https://xsmmc.caldson.us.ci/API_VTXPAY.html?amount={usd}"
        try:
            webbrowser.open(url)
            self.toast = f"已打开充值页：${usd} → {vtx:.2f} VTX"
        except Exception as exc:
            self.toast = f"无法打开浏览器：{exc}"
        self.toast_timer = 3.2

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

    def _buy_dlc(self, key):''')

# phone purchase + hotbar open
src = src.replace('''        if kind == "speed":''','''        if kind == "phone":
            p.money -= price
            self.money = p.money
            self.phone_owned = True
            self.inventory.add("手机", "phone", 0.0, 1)
            self.toast = "买下手机 · 按 1-9 选中后使用打开 App"
            self.toast_timer = 2.8
            return
        if kind == "speed":''')
src = src.replace('''    def _use_hotbar(self, index):
        p = self.player''','''    def _use_hotbar(self, index):
        p = self.player
        item = self.inventory.slots[index] if 0 <= index < len(self.inventory.slots) else None
        if item is not None and getattr(item, "kind", "") == "phone":
            self.inventory.selected = index
            self.screens.open(ui.phone_screen(self))
            self.state = "phone"
            return''')

# V toggles riding
src = src.replace('''        elif key == K.E and self.state == "play":''','''        elif key == K.V:
            if self.vehicle:
                self.riding = not self.riding
                p = self.player
                p.vehicle_speed = self.vehicle["speed"] if self.riding else 0.0
                self.toast = ("上车：" + self.vehicle["name"]) if self.riding else "下车"
                self.toast_timer = 1.8
        elif key == K.E and self.state == "play":''')

# recycle marker colour (minimap + world map)
src = src.replace('"recycle": (0.45, 1.0, 0.52),', '"recycle": (1.0, 0.62, 0.15),')
src = src.replace('((0.45, 1.0, 0.52), "废品回收站（$1/瓶）"),', '((1.0, 0.62, 0.15), "废品回收点 / 站（$1/瓶）"),')

APP.write_text(src, encoding="utf-8")
print("app/ui features patched")
