import pathlib
p = pathlib.Path("src/arica/ui.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''def map_screen(app):''','''def recycle_screen(app):
    n = app.inventory.bottle_count()
    total = n * config.BOTTLE_SELL_PRICE
    items = [
        {"label": f"出售全部空瓶子 ×{n}",
         "sub": f"{config.BOTTLE_SELL_PRICE:.2f} $/个 · 共 ${total:.2f}",
         "price": f"${total:.2f}" if n else "",
         "action": "sell_bottles", "disabled": n <= 0},
        {"label": "离开", "action": "close"},
    ]
    return Screen("recycle", "废品回收站", items, footer="↑↓ 选择   Enter 出售   Esc 离开",
                  detail="大街上 60% 的刷新点会出空瓶子；捡起来拿来这里卖，每个 $1.00。")


def map_screen(app):''')
s = s.replace('''    return Screen("title", "Arica Kingdom", items, footer="↑↓ 选择   Enter 确认",
                  detail="版本 0.1.0v · 伊吾市术枯区 · 154 平方公里开放城市")''','''    return Screen("title", "Arica Kingdom", items, footer="↑↓ 选择   Enter 确认",
                  detail=f"版本 {config.GAME_VERSION} · 伊吾市术枯区 · 154 平方公里开放城市")''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")

# close screen state
s = s.replace('''        if self.state in ("pause", "dlc", "shop", "job", "property", "ticket", "map"):
            self.state = "play"''','''        if self.state in ("pause", "dlc", "shop", "job", "property", "ticket", "map", "recycle"):
            self.state = "play"''')

# screen action sell bottles
s = s.replace('''        elif action == "metro_map":
            self.screens.open(ui.map_screen(self))''','''        elif action == "sell_bottles":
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
            self.screens.open(ui.map_screen(self))''')

# shop buy -> inventory for consumables
s = s.replace('''        elif kind == "food":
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
            self.toast = f"使用了{name} · HP +15"''','''        elif kind in ("food", "drink", "heal40", "heal15"):
            n = self.inventory.add(name, kind, hunger if kind in ("food", "drink") else (40 if kind == "heal40" else 15))
            if n == 0:
                self.toast = "物品栏已满 · 先按 1-9 用掉一些"
                self.toast_timer = 2.4
                return
            self.toast = f"已放入物品栏：{name} ×{n}（按数字键使用）"
            self.toast_timer = 2.4''')
# buy_good charged before inventory check: need to move deduction after successful add
s = s.replace('''        p.money -= price
        self.money = p.money
        if kind in ("food", "drink", "heal40", "heal15"):
            n = self.inventory.add(name, kind, hunger if kind in ("food", "drink") else (40 if kind == "heal40" else 15))
            if n == 0:
                self.toast = "物品栏已满 · 先按 1-9 用掉一些"
                self.toast_timer = 2.4
                return''','''        if kind in ("food", "drink", "heal40", "heal15"):
            n = self.inventory.add(name, kind, hunger if kind in ("food", "drink") else (40 if kind == "heal40" else 15))
            if n == 0:
                self.toast = "物品栏已满 · 先按 1-9 用掉一些"
                self.toast_timer = 2.4
                return
            p.money -= price
            self.money = p.money
            self.toast = f"已放入物品栏：{name} ×{n}（按数字键使用）"
            self.toast_timer = 2.4
            return
        p.money -= price
        self.money = p.money
        if kind in ("food", "drink", "heal40", "heal15"):''')

# help + version strings
s = s.replace('''            "WASD 移动 · 鼠标 视角 · Shift 冲刺 · Space 跳跃",
            "E 互动（进店 / 地铁 / 租车 / 打工）· F1 帮助",
            "F2 或 1/2/3 切换画质 · F4 DLC 商店 · F5 保存 · Esc 暂停",
            "地铁：售票机买票 → 过闸 → 楼梯下站台 → 车门开启时上车",''','''            "WASD 移动 · 鼠标 视角 · Shift 冲刺 · Space 跳跃",
            "E 互动 / 捡瓶子 · 1-9 物品栏 · P 小地图 · F1 帮助",
            "F2 切换画质 · F4 DLC 商店 · F5 保存 · Esc 暂停",
            "地铁：售票机买票 → 过闸 → 楼梯下站台 → 车门开启时上车",
            "大街 60% 的刷新点有空瓶子，每 10 km 一座废品回收站（$1/个）",''')
s = s.replace('''            ui.text("ARICA KINGDOM  0.1.0v", 18, h - 30, 12, (0.85, 0.88, 0.95, 0.55))''','''            ui.text(f"ARICA KINGDOM  {config.GAME_VERSION}", 18, h - 30, 12, (0.85, 0.88, 0.95, 0.55))''')
s = s.replace('''            ui.text(f"{names.get(district, '伊吾市术枯区')}  ({mp[0]:.0f}, {mp[1]:.0f})", 18, h - 30, 12,
                    (0.85, 0.88, 0.95, 0.55))''','''            ui.text(f"{names.get(district, '伊吾市术枯区')}  ({mp[0]:.0f}, {mp[1]:.0f})", 18, h - 30, 12,
                    (0.85, 0.88, 0.95, 0.55))
            self.draw_hotbar(ui, w, h)
            if self.minimap:
                self.draw_minimap(ui, w, h)''')
p.write_text(s, encoding="utf-8")
print("ok")
