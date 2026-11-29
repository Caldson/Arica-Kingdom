# -*- coding: utf-8 -*-
"""2.0.0 app: resort access, tickets, hotels, phone app routing."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"

src = APP.read_text(encoding="utf-8")

src = src.replace('''        self.phone_owned = False''','''        self.phone_owned = False
        self.resort_ticket = False
        self.resort_hotel_days = 0
        self.resort_inside = False''', 1)

# dock anchor
src = src.replace('''            elif kind == "bus_stop":''','''            elif kind == "resort_dock":
                z = z - W.W(poi.d) * 0.5 - 3.0
                radius = 9.0
            elif kind == "bus_stop":''')

# label
src = src.replace('''            "bus_stop": "[E] %s · 公交乘车" % best.name,''','''            "bus_stop": "[E] %s · 公交乘车" % best.name,
            "resort_dock": "[E] %s · 登岛" % best.name,''')

# interaction
src = src.replace('''        elif kind == "bus_stop":''','''        elif kind == "resort_dock":
            self._enter_resort()
        elif kind == "bus_stop":''')

# phone app + resort actions
src = src.replace('''        elif action == "phone_food":''','''        elif action == "phone_resort":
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
        elif action == "phone_food":''')

# resort interior interactions
src = src.replace('''        elif action == "resort_hotel":''','''        elif action == "resort_hotel":''')
src = src.replace('''        elif action == "home_sleep":''','''        elif action == "resort_hotel":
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
        elif action == "home_sleep":''')

# enter resort helper before _buy_vehicle
src = src.replace('''    def _buy_vehicle(self, veh):''','''    def _enter_resort(self):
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

    def _buy_vehicle(self, veh):''')

# reset resort flag on exit
src = src.replace('''        self.mode = "city"
        self.interior = None''','''        self.mode = "city"
        self.resort_inside = False
        self.interior = None''')

# HUD resort banner
src = src.replace('''            if self.mode == "interior":
                kiosk = getattr(self.interior, "kind", "")''','''            if getattr(self.interior, "kind", "") == "resort":
                ui.text("APRICTRA 度假岛 · 5 km² · 酒店 %d 天" % self.resort_hotel_days,
                        20, 56, 14, (0.95, 0.90, 0.70, 0.95))
            elif self.mode == "interior":
                kiosk = getattr(self.interior, "kind", "")''')

# save/load resort state
src = src.replace('''            "ticket": bool(self.ticket),''','''            "ticket": bool(self.ticket),
            "resort_ticket": bool(self.resort_ticket),
            "resort_hotel_days": int(self.resort_hotel_days),''')
src = src.replace('''                self.house_name = str(data.get("house_name", "") or "")''','''                self.house_name = str(data.get("house_name", "") or "")
                self.resort_ticket = bool(data.get("resort_ticket", False))
                self.resort_hotel_days = int(data.get("resort_hotel_days", 0) or 0)''')

APP.write_text(src, encoding="utf-8")
print("resort app wiring done")
