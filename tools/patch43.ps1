import pathlib
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.spawn = (0.0, 0.0, 5.6)
        self.spawn_yaw = math.pi''','''        self.spawn = (0.0, 0.0, 3.2)
        self.spawn_yaw = math.pi''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("enter"):
            self._debug_enter(CLI["enter"])''','''        if CLI.get("enter"):
            self._debug_enter(CLI["enter"])
        if CLI.get("screen"):
            self._debug_screen(CLI["screen"])''')
s = s.replace('''    def colliders_at(self, pos, radius=42.0):''','''    def _debug_screen(self, name):
        if name == "shop":
            shop = W.SHOPS[0]
            self.interior = interiors.build_shop_scene(self.gfx, shop)
            self.mode = "interior"
            self.screens.open(ui.shop_screen(self, shop))
        elif name == "dlc":
            self.screens.open(ui.dlc_screen(self))
        elif name == "pause":
            self.screens.open(ui.pause_screen(self))
        elif name == "title":
            self.screens.open(ui.title_screen(self))
        elif name == "ticket":
            self.screens.open(ui.ticket_screen(self))
        elif name == "property":
            self.screens.open(ui.property_screen(self))
        elif name == "map":
            self.screens.open(ui.map_screen(self))

    def colliders_at(self, pos, radius=42.0):''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
s = s.replace('    parser.add_argument("--enter", default="")', '    parser.add_argument("--enter", default="")\n    parser.add_argument("--screen", default="")')
s = s.replace('    app.CLI["enter"] = args.enter', '    app.CLI["enter"] = args.enter\n    app.CLI["screen"] = args.screen')
p.write_text(s, encoding="utf-8")
print("ok")
