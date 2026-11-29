import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
block = '''        if CLI.get("ride_test"):
            if self.frames == 4:
                self.current_line = 1
                self.current_station = "三奇站"
                self.ticket = True
                self.ticket_line = 1
                self.metro.trains[("三奇站", 1)] = metro_mod.Train("三奇站", 1, 1)
                self._enter_platform()
            elif self.frames == 8 and getattr(self.interior, "kind", "") == "platform":
                self._try_board()
                if self.train_ride:
                    self.train_ride["left"] = 0.15
                print("RIDE board mode", self.mode, self.train_ride)
            elif self.frames == 12 and self.train_ride:
                print("RIDE arrive", self.train_ride)
                self._on_press(self.wnd.keys.E)
                print("RIDE alight mode", self.mode, getattr(self.interior, "kind", None),
                      self.current_station)
'''
s = s.replace(block, "")
s = s.replace('''    def update_play(self, dt):
        p = self.player''','''    def update_play(self, dt):
        p = self.player
''' + block)
p.write_text(s, encoding="utf-8")
print("moved ride test")
