# -*- coding: utf-8 -*-
"""0.2.0: bullet-proof saving - street coords, inventory, money, house, autosave, save-on-close."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"

LOAD_SAVE = '''    def _load_save(self, force=False):
        if (CLI["shot"] or CLI["play"]) and not force:
            return False
        paths = [self._save_path()]
        legacy = os.path.join(_appdata_dir(), "save.json")
        if legacy not in paths:
            paths.append(legacy)
        for path in paths:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                continue
            try:
                self.money = float(data.get("money", self.money))
                self.hp = float(data.get("hp", self.hp))
                self.hunger = float(data.get("hunger", self.hunger))
                self.house_owned = bool(data.get("house", False))
                self.owned_dlc.update(data.get("dlc", []))
                self.inventory.from_save(data.get("inv", []))
                self.bottles.taken.update(data.get("bottles", []))
                self.minimap = True
                pos = data.get("pos")
                if pos and len(pos) >= 2:
                    self.player.pos = np.array([W.W(float(pos[0])), 0.0, W.W(float(pos[1]))], F32)
                self.player.money = self.money
                self.player.hp = self.hp
                self.player.hunger = self.hunger
                self.autosave_timer = 0.0
                print("SAVE loaded", path, "money", self.money, "pos", pos,
                      "inv", self.inventory.used_slots(), "house", self.house_owned)
                return True
            except Exception as exc:
                print("SAVE load error", path, exc)
        print("SAVE none found", paths)
        return False

'''

WRITE_SAVE = '''    def _write_save(self, silent=False):
        pos = self.player.pos
        if self.mode != "city" and self.return_pos is not None:
            # indoors: store the street position you left from, not interior coords
            pos = self.return_pos
        data = {
            "version": config.GAME_VERSION,
            "account": self.account or "",
            "saved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "money": round(float(self.player.money), 2),
            "hp": round(float(self.player.hp), 2),
            "hunger": round(float(self.player.hunger), 2),
            "house": bool(self.house_owned),
            "dlc": sorted(self.owned_dlc),
            "pos": [round(float(pos[0]) / W.S, 2), round(float(pos[2]) / W.S, 2)],
            "yaw": round(float(self.player.yaw), 3),
            "inv": self.inventory.to_save(),
            "bottles": sorted(self.bottles.taken)[:4000],
            "minimap": True,
            "ticket": bool(self.ticket),
            "bike": None if not self.bike else {"time": round(self.bike["time"], 1)},
        }
        try:
            path = self._save_path()
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self.autosave_timer = 0.0
            if not silent:
                self.toast = "已保存 · 坐标 / 物品 / 钱财 / 房产"
                self.toast_timer = 2.2
            print("SAVE written", path, data["money"], data["pos"])
            return True
        except Exception as e:
            if not silent:
                self.toast = "保存失败：%s" % e
                self.toast_timer = 3.0
            print("SAVE write error", e)
            return False

    def _on_close(self):
        try:
            if not CLI["shot"]:
                self._write_save(silent=True)
        except Exception:
            pass

'''


def main():
    src = APP.read_text(encoding="utf-8")

    # replace load
    start = src.index("    def _load_save(self):")
    end = src.index("    # ------------------------------------------------------------------ login")
    src = src[:start] + LOAD_SAVE + src[end:]

    # replace write save
    start = src.index("    def _write_save(self):")
    end = src.index("    # ------------------------------------------------------------------ login", start)
    # the login section marker appears before write; find next method after write
    m = src.index("    def _load_entitlements(self):")
    src = src[:start] + WRITE_SAVE + src[m:]

    # autosave fields + close hook
    src = src.replace('''        self.near_bottle = None
        self.minimap = True''','''        self.near_bottle = None
        self.minimap = True
        self.autosave_timer = 0.0''')
    src = src.replace('''        if not CLI["shot"]:
            self._apply_mouse_mode()''','''        if not CLI["shot"]:
            self._apply_mouse_mode()
        try:
            self.wnd.close_func = self._on_close
        except Exception:
            pass''')

    # autosave in play loop
    src = src.replace('''        if self.job:
            self.job["left"] -= dt''','''        if self.state == "play" and not self.screens.is_open():
            self.autosave_timer += dt
            if self.autosave_timer >= 60.0:
                self._write_save(silent=True)
        if self.job:
            self.job["left"] -= dt''')

    # save when pausing
    src = src.replace('''            if self.state == "play":
                self.screens.open(ui.pause_screen(self))
                self.state = "pause"''','''            if self.state == "play":
                self._write_save(silent=True)
                self.screens.open(ui.pause_screen(self))
                self.state = "pause"''')

    # save right after buying a house / finishing a job
    src = src.replace('''            self.house_owned = True
            self.toast = "买下了东河小区的一居室 · 可以回家睡觉存档了"''','''            self.house_owned = True
            self._write_save(silent=True)
            self.toast = "买下了东河小区的一居室 · 可以回家睡觉存档了"''')
    src = src.replace('''        self.toast = f"工作结束 · 获得 ${pay:.2f}"
        self.toast_timer = 3.0
        self.job = None''','''        self.toast = f"工作结束 · 获得 ${pay:.2f}"
        self.toast_timer = 3.0
        self.job = None
        self._write_save(silent=True)''')

    # debug save/load test flags
    src = src.replace('''        if CLI.get("worldmap") and self.playing:''','''        if CLI.get("save_test"):
            self.player.pos = np.array([W.W(20.0), 0.0, W.W(30.0)], F32)
            self.player.money = 777.0
            self.hp = 55.0
            self.house_owned = True
            self.inventory.add("空瓶子", "bottle", 0.0, 3)
            self._write_save(silent=True)
            print("SAVETEST", self._save_path(), self.player.money, self.house_owned,
                  self.inventory.bottle_count())
        if CLI.get("load_test"):
            ok = self._load_save(force=True)
            print("LOADTEST", ok, self.player.money, self.player.hp, self.house_owned,
                  self.inventory.bottle_count(), self.player.map_pos)
        if CLI.get("worldmap") and self.playing:''')

    APP.write_text(src, encoding="utf-8")

    # CLI wiring
    main_py = ROOT / "src" / "main.py"
    ms = main_py.read_text(encoding="utf-8")
    if '"--save-test"' not in ms:
        ms = ms.replace('    parser.add_argument("--worldmap", action="store_true")',
                        '    parser.add_argument("--worldmap", action="store_true")\n'
                        '    parser.add_argument("--save-test", action="store_true")\n'
                        '    parser.add_argument("--load-test", action="store_true")')
        ms = ms.replace('    app.CLI["worldmap"] = args.worldmap',
                        '    app.CLI["worldmap"] = args.worldmap\n'
                        '    app.CLI["save_test"] = args.save_test\n'
                        '    app.CLI["load_test"] = args.load_test')
        main_py.write_text(ms, encoding="utf-8")
    print("saving hardened")


if __name__ == "__main__":
    main()
