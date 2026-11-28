import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
start = s.index("    def _buy_good(self, good):")
end = s.index("    def _buy_house(self):")
new = '''    def _buy_good(self, good):
        name, price, hunger, kind = good
        p = self.player
        if p.money < price:
            self.toast = "钱不够"
            self.toast_timer = 1.5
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

'''
s = s[:start] + new + s[end:]
p.write_text(s, encoding="utf-8")
print("ok")
