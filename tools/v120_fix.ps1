import pathlib, json
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
# bus stop marker colour
s = s.replace('"recycle": (1.0, 0.62, 0.15),', '"recycle": (1.0, 0.62, 0.15), "bus_stop": (1.0, 0.85, 0.25),')
# bus test debug
s = s.replace('''        if CLI.get("ride_test"):''','''        if CLI.get("bus_test"):
            if self.frames == 5:
                self._bus_ride(1)
                if self.bus_ride:
                    self.bus_ride["left"] = 0.05
                print("BUSTEST start", self.bus_ride)
            elif self.frames == 12 and not self.bus_ride:
                print("BUSTEST arrived pos", self.player.map_pos)
        if CLI.get("ride_test"):''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
if '"--bus-test"' not in s:
    s = s.replace('    parser.add_argument("--ride-test", action="store_true")', '    parser.add_argument("--ride-test", action="store_true")\n    parser.add_argument("--bus-test", action="store_true")')
    s = s.replace('    app.CLI["ride_test"] = args.ride_test', '    app.CLI["ride_test"] = args.ride_test\n    app.CLI["bus_test"] = args.bus_test')
    p.write_text(s, encoding="utf-8")
print("ok")
