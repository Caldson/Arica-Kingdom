# -*- coding: utf-8 -*-
"""1.1.1: recharge balance detection + working map drag."""
import pathlib
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"
UI = ROOT / "src" / "arica" / "ui.py"

src = APP.read_text(encoding="utf-8")

# balance / pending state
src = src.replace('''        self.map_zoom = 1.0''','''        self.vtx_balance = None
        self._balance_result = None
        self._balance_running = False
        self._topup_pending = None
        self._topup_checked = 0.0
        self.map_zoom = 1.0''')

# balance helpers before _open_topup
src = src.replace('''    def _open_topup(self, usd):''','''    def _refresh_balance(self):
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

    def _open_topup(self, usd):''')

# open topup: remember current balance + open page + start detection
src = src.replace('''        try:
            webbrowser.open(url)
            self.toast = f"已打开充值页：${usd} → {vtx:.2f} VTX"
        except Exception as exc:
            self.toast = f"无法打开浏览器：{exc}"
        self.toast_timer = 3.2''','''        self._topup_pending = {"usd": usd, "vtx": vtx, "before": self.vtx_balance,
                               "at": time.time()}
        self._topup_checked = time.time() + 1.0
        try:
            webbrowser.open(url)
            self.toast = f"已打开充值页：${usd} → {vtx:.2f} VTX · 支付后自动检测到账"
        except Exception as exc:
            self.toast = f"无法打开浏览器：{exc}"
        self.toast_timer = 3.2
        self._refresh_balance()''')

# topup screen shows balance
src = src.replace('''        elif action == "topup":
            self.screens.open(ui.topup_screen(self))''','''        elif action == "topup":
            self._refresh_balance()
            self.screens.open(ui.topup_screen(self))''')

# poll balance results in update_play
src = src.replace('''    def update_play(self, dt):
        p = self.player''','''    def update_play(self, dt):
        p = self.player
        if self._balance_result is not None:
            self.vtx_balance = self._balance_result
            self._balance_result = None
            pend = self._topup_pending
            if pend is not None:
                before = pend["before"] if pend["before"] is not None else 0.0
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
                self._refresh_balance()''')

# map drag: use incremental deltas (virtual pixels) for both motion and drag events
src = src.replace('''    def on_mouse_position_event(self, x, y, dx, dy):
        if self.state == "worldmap":
            if self._map_drag is not None:
                vx, vy = self._ui_mouse(x, y)
                px, py = self._map_drag
                self._map_drag = (x, y)
                half = W.MAP_EXTENT * W.S / max(0.4, min(12.0, self.map_zoom))
                scale = 556.0 / (2 * half)
                self.map_center[0] -= (vx - px) / scale
                self.map_center[1] += (vy - py) / scale
                lim = W.MAP_EXTENT * W.S
                self.map_center[0] = max(-lim, min(lim, self.map_center[0]))
                self.map_center[1] = max(-lim, min(lim, self.map_center[1]))
            return''','''    def _pan_map(self, dx, dy):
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
        if self.state == "worldmap":
            if self._map_drag:
                self._pan_map(dx, dy)
            return''')
src = src.replace('''        if self.state == "worldmap":
            if button == 1:
                self._map_drag = (x, y)
            return''','''        if self.state == "worldmap":
            if button == 1:
                self._map_drag = True
            return''')
src = src.replace('''    def on_mouse_release_event(self, x, y, button):
        if self.state == "worldmap":
            self._map_drag = None''','''    def on_mouse_release_event(self, x, y, button):
        if self.state == "worldmap":
            self._map_drag = False''')

APP.write_text(src, encoding="utf-8")

# topup screen shows balance
src = UI.read_text(encoding="utf-8")
src = src.replace('''    return Screen("topup", "充值 · Vitual XRing", items, footer="↑↓ 选择   Enter 打开充值页   Esc 离开",
                  detail="1 美元 = 0.05 VTX；选择档位后会打开 Vitual XRing 充值页完成支付。")''','''    bal = getattr(app, "vtx_balance", None)
    bal_text = "检测中…" if bal is None else f"{bal:.2f} VTX"
    return Screen("topup", "充值 · Vitual XRing", items, footer="↑↓ 选择   Enter 打开充值页   Esc 离开",
                  detail=f"当前余额：{bal_text} · 1 美元 = 0.05 VTX\\n选择档位后会打开充值页，支付完成后游戏内会自动检测到账。")''')
UI.write_text(src, encoding="utf-8")
print("1.1.1 fixes patched")
