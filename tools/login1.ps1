import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")

s = s.replace('''import json
import math
import os
import sys
import time''','''import json
import math
import os
import re
import sys
import threading
import time''')

# --- account / login state fields
s = s.replace('''        self.account = None
        self.login = {"user": "", "pass": "", "field": "user", "busy": False, "error": ""}''','''''')
s = s.replace('''        self.playing = bool(CLI["play"])
        self.started = False
        self.state = "play" if self.playing else "title"''','''        self.playing = bool(CLI["play"])
        self.started = False
        self.state = "play" if self.playing else "title"
        self.account = None
        self.account_name = ""
        self.vtx_token = ""
        self.login = {"user": "", "pass": "", "field": "user", "busy": False, "error": "", "_result": None}
        self.require_login = not (CLI.get("no_login") or CLI.get("play") or CLI.get("shot"))
        if self.require_login:
            self.state = "login"
            self.playing = False''')

# --- save path per account
s = s.replace('''    def _save_path(self):
        return os.path.join(_appdata_dir(), "save.json")''','''    def _save_path(self):
        name = self.account or "guest"
        safe = re.sub(r"[^0-9A-Za-z_.\\-]", "_", name)[:48] or "guest"
        return os.path.join(_appdata_dir(), f"save_{safe}.json")''')

# --- don't load save before login
s = s.replace('''        self._load_entitlements()
        self._load_save()''','''        self._load_entitlements()
        if not self.require_login:
            self._load_save()''')

# --- login helpers (insert before _write_save)
s = s.replace('''    def _write_save(self):''','''    # ------------------------------------------------------------------ login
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
        threading.Thread(target=self._login_worker, args=(user, pw), daemon=True).start()

    def _login_worker(self, user, pw):
        try:
            from . import vtx_sdk
            api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
            data = api.login(user, pw)
            acct = data.get("account") or {}
            self.login["_result"] = ("ok", user, acct, data.get("token", ""))
        except Exception as exc:
            self.login["_result"] = ("err", str(exc))

    def _poll_login(self):
        res = self.login.get("_result")
        if not res:
            return
        self.login["_result"] = None
        self.login["busy"] = False
        if res[0] == "ok":
            _, user, acct, token = res
            self.account = user
            self.account_name = acct.get("username") or user
            self.vtx_token = token
            self._load_save()
            self.player.money = self.money
            self.player.hp = self.hp
            self.player.hunger = self.hunger
            if self.player.pos[0] == 0 and self.player.pos[2] == 0:
                self.player.pos = np.array([W.W(0.0), 0.0, W.W(0.0)], F32)
            self.state = "title"
            self.playing = False
            self.screens.open(ui.title_screen(self))
            self.toast = f"已登录 {self.account_name} · 存档已绑定账号"
            self.toast_timer = 3.0
        else:
            self.login["error"] = res[1] or "登录失败"

    def _write_save(self):''')

# --- key handling for login state (top of _on_press)
s = s.replace('''    def _on_press(self, key):
        K = self.wnd.keys
        if self.screens.is_open():''','''    def _on_press(self, key):
        K = self.wnd.keys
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
        if self.screens.is_open():''')

# --- unicode text input
s = s.replace('''    def on_mouse_position_event(self, x, y, dx, dy):''','''    def on_unicode_char_entered(self, char: str):
        if self.state != "login" or self.login["busy"]:
            return
        for ch in char:
            if ord(ch) < 32 or ord(ch) == 127:
                continue
            f = self.login["field"]
            if len(self.login[f]) < 48:
                self.login[f] += ch
            self.login["error"] = ""

    def on_mouse_position_event(self, x, y, dx, dy):''')

# --- don't fly while on the login screen; poll login; render login
s = s.replace('''        self.gfx.time += dt
        if self.playing:
            self.update_play(dt)
        elif not CLI["shot"]:
            self.update_fly(dt)''','''        self.gfx.time += dt
        if self.state == "login":
            self._poll_login()
        if self.playing:
            self.update_play(dt)
        elif not CLI["shot"] and self.state != "login":
            self.update_fly(dt)''')

# --- login overlay in HUD
s = s.replace('''        if self.help:
            self.draw_help()''','''        if self.state == "login":
            self.draw_login()
        if self.help:
            self.draw_help()''')

# --- account name near money
s = s.replace('''            ui.text(f"$ {p.money:,.2f}", w // 2, 19, 15, (0.55, 0.95, 0.65, 1.0), bold=True, align="center", shadow=False)''','''            ui.text(f"$ {p.money:,.2f}", w // 2, 19, 15, (0.55, 0.95, 0.65, 1.0), bold=True, align="center", shadow=False)
            if self.account_name:
                ui.text(f"VTX · {self.account_name}", w // 2, 48, 11, (0.65, 0.78, 0.95, 0.9),
                        align="center", shadow=False)''')
p.write_text(s, encoding="utf-8")
print("ok")
