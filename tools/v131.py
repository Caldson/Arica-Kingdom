import pathlib
p = pathlib.Path("src/arica/actors.py")
s = p.read_text(encoding="utf-8")
s = s.replace("right = np.array([math.cos(player.cam_yaw), 0, -math.sin(player.cam_yaw)], F32)",
              "right = np.array([-math.cos(player.cam_yaw), 0, math.sin(player.cam_yaw)], F32)")
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _close_screen(self):
        s = self.screens.screen
        self.screens.close()
        if self.state in ("pause", "dlc", "shop", "job", "property", "ticket", "map", "recycle"):
            self.state = "play"
        elif self.state == "title":
            pass''','''    def _close_screen(self):
        state = self.state
        self.screens.close()
        if state == "title":
            return
        # any gameplay screen/menu returns to a fully playable third-person state
        self.state = "play"
        self.playing = True
        try:
            self.tpcam.update(self.player, self.colliders_at(self.player.pos), 0.016)
            self._set_mouse(True)
        except Exception:
            pass''')
p.write_text(s, encoding="utf-8")
print("1.3.1 fixes")
