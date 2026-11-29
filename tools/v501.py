import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")

# replace G shortcut with F9 (typing-safe) + shared method
old='''        if self.state == "login" and key == K.G and not self.login.get("busy"):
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
            return
'''
new='''        if self.state == "login" and key == K.F9 and not self.login.get("busy"):
            self._start_guest()
            return
'''
if old not in s: raise SystemExit("G block missing")
s=s.replace(old,new)

# add method
s=s.replace('''    def _open_topup(self, usd):''','''    def _start_guest(self):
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

    def _open_topup(self, usd):''')

# login UI button + hint
s=s.replace('''        ui.text("Enter 登录   Tab 切换输入框   Esc 退出", px + 40, py + ph - 34, 12,
                (0.55, 0.62, 0.74, 0.9), shadow=False)''','''        ui.rect(px + 40, py + ph - 118, 240, 40, (0.10, 0.16, 0.24, 0.95), 8)
        ui.text("游客模式（无需登录）", px + 56, py + ph - 108, 14, (0.8, 0.9, 1.0, 0.95), shadow=False)
        ui.text("Enter 登录   Tab 切换输入框   F9/点击游客模式   Esc 退出", px + 40, py + ph - 34, 12,
                (0.55, 0.62, 0.74, 0.9), shadow=False)''')

# mouse click on guest button
s=s.replace('''    def on_mouse_press_event(self, x, y, button):
        if self.state == "play"''','''    def on_mouse_press_event(self, x, y, button):
        if self.state == "login" and button == 1:
            vx, vy = self._ui_mouse(x, y)
            pw, ph = 620, 430
            px, py = self.ui.w / 2 - pw / 2, self.ui.h / 2 - ph / 2
            if px + 40 <= vx <= px + 280 and py + ph - 118 <= vy <= py + ph - 78:
                self._start_guest()
                return
        if self.state == "play"''')
p.write_text(s,encoding="utf-8")

root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "5.0.0v"','GAME_VERSION = "5.0.1v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("5.0.0.0","5.0.1.0").replace("5.0.0v","5.0.1v").replace("5, 0, 0, 0","5, 0, 1, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("5.0.0v","5.0.1v").replace("5.0.0","5.0.1"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="5.0.1v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("5.0.1 patched")
