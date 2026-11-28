import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _apply_mouse_mode(self):
        try:
            # Exclusive mode captures the mouse for camera look and makes the
            # platform cursor disappear while the window has focus.
            self.wnd.mouse_exclusivity = not self.show_mouse
            self.wnd.cursor = bool(self.show_mouse)
        except Exception:
            pass''','''    def _set_os_cursor(self, visible):
        try:
            import ctypes
            user32 = ctypes.windll.user32
            if visible:
                user32.SetCursor(user32.LoadCursorW(None, 32512))  # IDC_ARROW
            else:
                user32.SetCursor(None)
        except Exception:
            pass

    def _apply_mouse_mode(self):
        try:
            # Exclusive mode captures the mouse for camera look.
            self.wnd.mouse_exclusivity = not self.show_mouse
            self.wnd.cursor = bool(self.show_mouse)
        except Exception:
            pass
        self._set_os_cursor(self.show_mouse)''')
s = s.replace('''    def on_render(self, time_s, frametime):
        self._sync_size()''','''    def on_render(self, time_s, frametime):
        self._sync_size()
        if not self.show_mouse and not CLI["shot"]:
            # belt and braces: keep the pointer off even if the backend resets it
            self._set_os_cursor(False)''')
p.write_text(s, encoding="utf-8")
print("ok")
