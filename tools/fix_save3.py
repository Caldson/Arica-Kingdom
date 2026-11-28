# -*- coding: utf-8 -*-
"""0.2.0: atomic saves with backups, tolerant loading and salvage of truncated JSON."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"

LOAD_SAVE = '''    @staticmethod
    def _salvage_save(text):
        """Best-effort read of a truncated save file (killed mid-write)."""
        out = {}
        for key in ("money", "hp", "hunger"):
            m = re.search(r'"%s"\\s*:\\s*(-?[0-9.]+)' % key, text)
            if m:
                out[key] = float(m.group(1))
        m = re.search(r'"house"\\s*:\\s*(true|false)', text)
        if m:
            out["house"] = m.group(1) == "true"
        m = re.search(r'"pos"\\s*:\\s*\\[\\s*(-?[0-9.]+)\\s*,\\s*(-?[0-9.]+)', text)
        if m:
            out["pos"] = [float(m.group(1)), float(m.group(2))]
        m = re.search(r'"inv"\\s*:\\s*(\\[.*?\\])', text, re.S)
        if m:
            try:
                out["inv"] = json.loads(m.group(1))
            except Exception:
                pass
        return out

    def _read_save_file(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
        except Exception:
            return None
        try:
            data = json.loads(text)
            return data if isinstance(data, dict) else None
        except Exception:
            data = self._salvage_save(text)
            if data:
                print("SAVE salvaged", path, sorted(data))
                self._save_warning = True
                return data
            return None

    def _load_save(self, force=False):
        if (CLI["shot"] or CLI["play"]) and not force:
            return False
        path = self._save_path()
        candidates = [path, path + ".bak", os.path.join(_appdata_dir(), "save.json"),
                      os.path.join(_appdata_dir(), "save.json.bak")]
        for cand in candidates:
            data = self._read_save_file(cand)
            if not data:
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
                self._loaded_from = cand
                print("SAVE loaded", cand, "money", self.money, "pos", pos,
                      "inv", self.inventory.used_slots(), "house", self.house_owned)
                return True
            except Exception as exc:
                print("SAVE load error", cand, exc)
        print("SAVE none found", candidates)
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
        }
        path = self._save_path()
        tmp = path + ".tmp"
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            if os.path.exists(path):
                try:
                    shutil.copy2(path, path + ".bak")
                except Exception:
                    pass
            os.replace(tmp, path)
            self.autosave_timer = 0.0
            if not silent:
                self.toast = "已保存 · 坐标 / 物品 / 钱财 / 房产"
                self.toast_timer = 2.2
            print("SAVE written", path, data["money"], data["pos"])
            return True
        except Exception as e:
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
            except Exception:
                pass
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


def replace_method(src, name, new_text):
    start = src.index("    def %s(self" % name)
    nxt = src.find("\n    # ---", start)
    if nxt < 0:
        nxt = src.find("\n    def ", start + 10)
    return src[:start] + new_text + src[nxt + 1:]


def main():
    src = APP.read_text(encoding="utf-8")
    src = replace_method(src, "_load_save", LOAD_SAVE)
    src = replace_method(src, "_write_save", WRITE_SAVE)

    # imports
    if "\nimport shutil\n" not in src:
        src = src.replace("\nimport re\n", "\nimport re\nimport shutil\n")

    # warning flag near autosave_timer
    src = src.replace('''        self.autosave_timer = 0.0''', '''        self.autosave_timer = 0.0
        self._save_warning = False''', 1)

    # surface load problems on the title screen
    src = src.replace('''            self.screens.open(ui.title_screen(self))
            self.toast = f"已登录 {self.account_name} · 存档已绑定账号"''', '''            self.screens.open(ui.title_screen(self))
            if getattr(self, "_save_warning", False):
                self.toast = "存档文件损坏，已尽量恢复（坐标可能回到出生点）"
            else:
                self.toast = f"已登录 {self.account_name} · 存档已绑定账号"''')

    APP.write_text(src, encoding="utf-8")
    print("atomic save ready")


if __name__ == "__main__":
    main()
