import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
start = s.index("    def _set_os_cursor(self, visible):")
end = s.index("    def _toggle_mouse(self):")
new = '''    def _apply_mouse_mode(self):
        try:
            # Exclusive mode captures the mouse for camera look and makes the
            # platform cursor disappear while the window has focus.
            self.wnd.mouse_exclusivity = not self.show_mouse
            self.wnd.cursor = bool(self.show_mouse)
        except Exception:
            pass

'''
s = s[:start] + new + s[end:]
p.write_text(s, encoding="utf-8")
print("ok")
