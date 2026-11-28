import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def on_resize(self, width, height):
        self.gfx.resize(width, height)
        self.ui.resize(width, height)
        self.camera.width = width
        self.camera.height = height''','''    def on_resize(self, width, height):
        # Framebuffer size is synced every frame in _sync_size(); the callback
        # values are logical window sizes and would fight it on high-DPI screens.
        pass''')
p.write_text(s, encoding="utf-8")
print("ok")
