# -*- coding: utf-8 -*-
"""0.2.0: sprint by double-tapping W or holding Ctrl (Shift still works)."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"


def main():
    src = APP.read_text(encoding="utf-8")

    # state fields
    src = src.replace('''        self.autosave_timer = 0.0
        self._save_warning = False''', '''        self.autosave_timer = 0.0
        self._save_warning = False
        self._last_w_press = 0.0
        self.sprint_tap = False''')

    # double-tap W detection (before the generic key handling returns)
    src = src.replace('''        if key == K.F5:''', '''        if key == K.W and self.playing and self.state == "play" and not self.screens.is_open():
            now = time.perf_counter()
            if now - self._last_w_press < 0.30:
                self.sprint_tap = True
            self._last_w_press = now
        if key == K.F5:''')

    # sprint input state
    src = src.replace('''        fwd = (1.0 if K.W in self.keys else 0.0) - (1.0 if K.S in self.keys else 0.0)
        strafe = (1.0 if K.D in self.keys else 0.0) - (1.0 if K.A in self.keys else 0.0)
        sprint = K.LEFT_SHIFT in self.keys''', '''        w_held = K.W in self.keys
        fwd = (1.0 if w_held else 0.0) - (1.0 if K.S in self.keys else 0.0)
        strafe = (1.0 if K.D in self.keys else 0.0) - (1.0 if K.A in self.keys else 0.0)
        if not w_held:
            self.sprint_tap = False
        ctrl = any(getattr(K, n, None) in self.keys for n in ("LEFT_CTRL", "RIGHT_CTRL"))
        sprint = bool(self.sprint_tap or ctrl or (K.LEFT_SHIFT in self.keys))
        self.sprinting = sprint and w_held''')

    # HUD indicator
    src = src.replace('''            ui.text(f"{p.hunger:.0f}%", bx + 268, by + 27, 10, (0.95, 0.9, 0.9, 0.9), shadow=False)''', '''            ui.text(f"{p.hunger:.0f}%", bx + 268, by + 27, 10, (0.95, 0.9, 0.9, 0.9), shadow=False)
            if getattr(self, "sprinting", False):
                ui.text("助跑中", bx + 30, by - 22, 11, (0.55, 0.95, 1.0, 0.95), shadow=False)''')

    # help text
    src = src.replace('''            "WASD 移动 · 鼠标转视角 · Shift 助跑 · 空格 跳跃",''', '''            "WASD 移动 · 鼠标转视角 · 双击 W / 按住 Ctrl 助跑 · 空格 跳跃",''')

    # test hook
    src = src.replace('''        if CLI.get("save_test"):''', '''        if CLI.get("sprint_test"):
            self._sprint_probe = {"start": None, "frame": 0}
        if CLI.get("save_test"):''')
    src = src.replace('''        if CLI.get("worldmap") and self.playing:''', '''        if CLI.get("sprint_test") and self.frames == 6:
            self.keys.add(K.W)
            self.keys.add(getattr(K, "LEFT_CTRL", K.LEFT_SHIFT))
            self._sprint_probe = {"start": self.player.pos.copy(), "frame": 6}
        if CLI.get("sprint_test") and self._sprint_probe.get("start") is not None and self.frames == 66:
            d = math.hypot(self.player.pos[0] - self._sprint_probe["start"][0],
                           self.player.pos[2] - self._sprint_probe["start"][2])
            print("SPRINTTEST distance %.2f m in %d frames (walk would be ~2.6 m/s)" % (d, 60))
        if CLI.get("worldmap") and self.playing:''')

    APP.write_text(src, encoding="utf-8")

    # CLI flag
    mp = ROOT / "src" / "main.py"
    s = mp.read_text(encoding="utf-8")
    if '"--sprint-test"' not in s:
        s = s.replace('    parser.add_argument("--load-test", action="store_true")',
                      '    parser.add_argument("--load-test", action="store_true")\n'
                      '    parser.add_argument("--sprint-test", action="store_true")')
        s = s.replace('    app.CLI["load_test"] = args.load_test',
                      '    app.CLI["load_test"] = args.load_test\n'
                      '    app.CLI["sprint_test"] = args.sprint_test')
        mp.write_text(s, encoding="utf-8")
    print("sprint added")


if __name__ == "__main__":
    main()
