import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _on_press(self, key):
        K = self.wnd.keys
        if self.state == "login":''','''    def _toggle_fullscreen(self):
        try:
            self.wnd.fullscreen = not bool(self.wnd.fullscreen)
            self.toast = "全屏" if self.wnd.fullscreen else "窗口模式"
            self.toast_timer = 1.4
        except Exception as exc:
            self.toast = f"切换全屏失败：{exc}"
            self.toast_timer = 2.5

    def _on_press(self, key):
        K = self.wnd.keys
        if key == K.F11:
            self._toggle_fullscreen()
            return
        if self.state == "login":''')
s = s.replace('''        elif key == K.F11:
            try:
                self.wnd.fullscreen = not bool(self.wnd.fullscreen)
                self.toast = "全屏" if self.wnd.fullscreen else "窗口模式"
                self.toast_timer = 1.4
            except Exception as exc:
                self.toast = f"切换全屏失败：{exc}"
                self.toast_timer = 2.5
        elif key == K.F1:''','''        elif key == K.F1:''')
p.write_text(s, encoding="utf-8")
print("ok")
