import pathlib
# interiors platform spawn + exit
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.spawn = (-52.0, 0.0, 1.0)
        self.add_point(-52.0, 1.6, 2.4, "楼梯 · 回到站厅", "metro_stairs", to="hall")
        self.add_point(0.0, -1.4, 3.0, "等待列车 · 车门开启时可上车", "metro_wait")
        self.add_point(0.0, 8.0, 2.4, "查看列车时刻", "metro_map")''','''        self.spawn = (0.0, 0.0, 4.0)
        self.add_point(-52.0, 1.6, 2.4, "楼梯 · 回到站厅", "metro_stairs", to="hall")
        self.add_point(0.0, 7.4, 2.4, "出站 · 回到站厅", "metro_stairs", to="hall")
        self.add_point(0.0, -1.4, 3.0, "等待列车 · 车门开启时可上车", "metro_wait")
        self.add_point(10.0, 7.4, 2.4, "查看列车时刻", "metro_map")''')
p.write_text(s, encoding="utf-8")

# app fixes
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if not self.playing and CLI["shot"]:
            pass''','''        if not self.playing and not CLI["shot"]:
            self.screens.open(ui.title_screen(self))
        if CLI.get("enter"):
            self._debug_enter(CLI["enter"])''')
s = s.replace('''        if self.state == "title" and not CLI["shot"]:
            self.screens.open(ui.title_screen(self)) if not self.screens.is_open() else None
''','''''')
s = s.replace('''    def colliders_at(self, pos, radius=42.0):''','''    def _debug_enter(self, what):
        self.playing = True
        self.state = "play"
        if what == "shop":
            poi = next(p for p in W.POIS if p.kind == "shop")
            self._enter_shop(poi)
        elif what == "metro":
            poi = next(p for p in W.POIS if p.kind == "metro_entrance")
            self._enter_station(poi)
        elif what == "home":
            self._enter_home()
        elif what == "platform":
            self._save_return()
            self._enter_room(interiors.build_platform(self.gfx, "三奇站"), "三奇站 · 站台")
        elif what == "train":
            self._save_return()
            self._enter_room(interiors.build_train(self.gfx), "列车")
            self.mode = "train"
            self.train_ride = {"dest": "伊甸路站", "left": 26.0, "from": "三奇站", "mins": 3}
        self._set_mouse(True)

    def colliders_at(self, pos, radius=42.0):''')
p.write_text(s, encoding="utf-8")

# main args
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--play", action="store_true")', '    parser.add_argument("--play", action="store_true")\n    parser.add_argument("--enter", default="")')
s = s.replace('    app.CLI["play"] = args.play', '    app.CLI["play"] = args.play\n    app.CLI["enter"] = args.enter')
p.write_text(s, encoding="utf-8")
print("ok")
