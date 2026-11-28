import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if not self.playing and not CLI["shot"]:
            self.screens.open(ui.title_screen(self))''','''        if not self.playing and not CLI["shot"] and not self.require_login:
            self.screens.open(ui.title_screen(self))''')
s = s.replace('''        self.require_login = not (CLI.get("no_login") or CLI.get("play") or CLI.get("shot"))''','''        self.require_login = not (CLI.get("no_login") or CLI.get("play") or CLI.get("shot"))
        if CLI.get("login_screen"):
            self.require_login = True''')
s = s.replace('''    def draw_hotbar(self, ui, w, h):''','''    def draw_login(self):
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
        ui.text("Enter 登录   Tab 切换输入框   Esc 退出", px + 40, py + ph - 34, 12,
                (0.55, 0.62, 0.74, 0.9), shadow=False)

    def draw_hotbar(self, ui, w, h):''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--bottles", type=int, default=0)', '    parser.add_argument("--bottles", type=int, default=0)\n    parser.add_argument("--no-login", action="store_true")\n    parser.add_argument("--login-screen", action="store_true")')
s = s.replace('    app.CLI["bottles"] = args.bottles', '    app.CLI["bottles"] = args.bottles\n    app.CLI["no_login"] = args.no_login\n    app.CLI["login_screen"] = args.login_screen')
p.write_text(s, encoding="utf-8")
print("ok")
