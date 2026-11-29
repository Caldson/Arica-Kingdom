import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def on_mouse_scroll_event(self, x, y, dx, dy):
        if self.state == "worldmap":
            f = 1.18 if dy > 0 else 1 / 1.18
            self.map_zoom = max(0.4, min(12.0, self.map_zoom * f))''','''    def on_mouse_scroll_event(self, x_offset, y_offset):
        if self.state == "worldmap":
            f = 1.18 if y_offset > 0 else 1 / 1.18
            self.map_zoom = max(0.4, min(12.0, self.map_zoom * f))''')
s = s.replace('''            if self.bike:''','''            if self.vehicle:
                ui.text(("骑行中 · %s" % self.vehicle["name"]) if self.riding else ("座驾：%s（V 上车）" % self.vehicle["name"]),
                        20, 76, 12, (0.95, 0.75, 0.95, 0.9))
            if self.bike:''')
p.write_text(s, encoding="utf-8")
print("ok")
