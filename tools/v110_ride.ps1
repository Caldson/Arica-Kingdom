import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if it is None and getattr(self.interior, "kind", "") == "platform":''','''        if it is None and getattr(self.interior, "kind", "") == "train":
            it = {"action": "train_door", "label": "车门", "x": 0.0, "z": 0.0, "r": 999.0}
        if it is None and getattr(self.interior, "kind", "") == "platform":''')
s = s.replace('''        if CLI.get("fake_library"):''','''        if CLI.get("ride_test"):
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
        if CLI.get("fake_library"):''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
if '"--ride-test"' not in s:
    s = s.replace('    parser.add_argument("--fake-library", default="")', '    parser.add_argument("--fake-library", default="")\n    parser.add_argument("--ride-test", action="store_true")')
    s = s.replace('    app.CLI["fake_library"] = args.fake_library', '    app.CLI["fake_library"] = args.fake_library\n    app.CLI["ride_test"] = args.ride_test')
    p.write_text(s, encoding="utf-8")
print("ok")
