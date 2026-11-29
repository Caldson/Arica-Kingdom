import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        elif key == K.E and self.state == "play":
            self.interact()''','''        elif key == K.E and self.state == "play":
            if self.mode == "train" and self.train_ride:
                if self.train_ride["phase"] == "dwell":
                    self._alight()
                else:
                    self.toast = "列车运行中 · 到站后再按 E 下车"
                    self.toast_timer = 1.6
            else:
                self.interact()''')
p.write_text(s, encoding="utf-8")
print("ok")
