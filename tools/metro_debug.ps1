import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("worldmap") and self.playing:''','''        if CLI.get("platform_shot"):
            from . import metro as metro_mod
            self.current_station = "三奇站"
            self.ticket = True
            self.metro.trains["三奇站"] = metro_mod.Train("三奇站", 1)
            self._enter_platform()
        if CLI.get("worldmap") and self.playing:''')
s = s.replace('''        if CLI.get("sprint_test"):''','''        if CLI.get("metro_flow"):
            if self.frames == 4 and getattr(self.interior, "kind", "") == "station":
                self.ticket = True
                self.player.pos = np.array([-13.0, 0.0, 3.6], F32)
                print("MFLOW hall ticket", self.ticket)
            elif self.frames == 8 and getattr(self.interior, "kind", "") == "station":
                print("MFLOW near", (self.nearby_interior or {}).get("action"), self.prompt)
                self.interact()
                print("MFLOW after interact kind", getattr(self.interior, "kind", None))
            elif self.frames == 14 and getattr(self.interior, "kind", "") == "platform":
                from . import metro as metro_mod
                st = self.current_station or "三奇站"
                self.metro.trains[st] = metro_mod.Train(st, 1)
                self.player.pos = np.array([0.0, 0.0, 1.0], F32)
                print("MFLOW platform train", self.metro.train_at(st) is not None)
            elif self.frames == 18 and getattr(self.interior, "kind", "") == "platform":
                print("MFLOW prompt", self.prompt)
                self.interact()
                print("MFLOW board mode", self.mode, "ride", self.train_ride)
        if CLI.get("sprint_test"):''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("src/main.py")
s = p.read_text(encoding="utf-8")
if '"--metro-flow"' not in s:
    s = s.replace('    parser.add_argument("--sprint-test", action="store_true")', '    parser.add_argument("--sprint-test", action="store_true")\n    parser.add_argument("--metro-flow", action="store_true")\n    parser.add_argument("--platform-shot", action="store_true")')
    s = s.replace('    app.CLI["sprint_test"] = args.sprint_test', '    app.CLI["sprint_test"] = args.sprint_test\n    app.CLI["metro_flow"] = args.metro_flow\n    app.CLI["platform_shot"] = args.platform_shot')
    p.write_text(s, encoding="utf-8")
print("ok")
