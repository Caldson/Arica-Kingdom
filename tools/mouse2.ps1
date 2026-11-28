import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _apply_mouse_mode(self):
        try:
            # exclusive mode both hides and captures the cursor
            self.wnd.mouse_exclusivity = not self.show_mouse
            self.wnd.cursor = self.show_mouse
        except Exception:
            pass''','''    def _set_os_cursor(self, visible):
        """Force the Windows cursor visibility counter to the requested state."""
        try:
            import ctypes
            user32 = ctypes.windll.user32
            if visible:
                for _ in range(16):
                    if user32.ShowCursor(1) >= 0:
                        break
            else:
                for _ in range(16):
                    if user32.ShowCursor(0) < 0:
                        break
        except Exception:
            pass

    def _apply_mouse_mode(self):
        try:
            # exclusive mode captures the mouse for camera look and hides the cursor
            self.wnd.mouse_exclusivity = not self.show_mouse
        except Exception:
            pass
        self._set_os_cursor(self.show_mouse)''')
p.write_text(s, encoding="utf-8")
print("ok")
