# -*- coding: utf-8 -*-
"""0.3.3: sync DLC purchased in the Vitual XRing store via /api/me library."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"

src = APP.read_text(encoding="utf-8")

# entitlements helper
src = src.replace('''    def _line_unlocked(self, line):''', '''    def _apply_entitlements(self, ids):
        added = []
        for iid in ids or []:
            if not iid or iid not in config.DLC:
                continue
            if iid not in self.owned_dlc:
                added.append(iid)
            self.owned_dlc.add(iid)
            for sub in config.DLC.get(iid, {}).get("bundle", []):
                self.owned_dlc.add(sub)
        if added:
            self._save_entitlements()
            print("DLC synced", added)
            self.toast = "已同步商店购买：" + "、".join(config.DLC[i]["name"] for i in added)
            self.toast_timer = 3.2
        return added

    def _sync_store_purchases(self):
        token = self.vtx_token
        if not token or getattr(self, "_store_sync_running", False):
            return

        self._store_sync_running = True

        def run():
            ids = []
            try:
                from . import vtx_sdk
                api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
                api.set_token(token)
                me = api.me()
                acc = me.get("account") or {}
                for entry in (acc.get("library") or []):
                    iid = entry.get("id") if isinstance(entry, dict) else entry
                    if iid:
                        ids.append(str(iid))
            except Exception as exc:
                print("store sync error", exc)
            self._store_sync_ids = ids
            self._store_sync_running = False

        import threading
        threading.Thread(target=run, daemon=True).start()

    def _line_unlocked(self, line):''')

# login worker also pulls the store library
src = src.replace('''            cloud = None
            try:
                cloud = api.get_data("arica-kingdom")
            except Exception:
                cloud = None
            self.login["_result"] = ("ok", user, acct, data.get("token", ""), cloud)''', '''            cloud = None
            try:
                cloud = api.get_data("arica-kingdom")
            except Exception:
                cloud = None
            library = []
            try:
                me = api.me()
                for entry in ((me.get("account") or {}).get("library") or []):
                    iid = entry.get("id") if isinstance(entry, dict) else entry
                    if iid:
                        library.append(str(iid))
            except Exception:
                library = []
            self.login["_result"] = ("ok", user, acct, data.get("token", ""), cloud, library)''')
src = src.replace('''            _, user, acct, token, cloud = res''', '''            _, user, acct, token, cloud, library = res''')
src = src.replace('''            try:
                if isinstance(cloud, dict):
                    self.owned_dlc.update(cloud.get("dlc", []))
                elif isinstance(cloud, list):
                    self.owned_dlc.update(cloud)
                self._save_entitlements()
            except Exception:
                pass''', '''            try:
                if isinstance(cloud, dict):
                    self.owned_dlc.update(cloud.get("dlc", []))
                elif isinstance(cloud, list):
                    self.owned_dlc.update(cloud)
                self._save_entitlements()
            except Exception:
                pass
            self._apply_entitlements(library)''')

# poll sync results once per frame
src = src.replace('''        if self.state == "login":
            self._poll_login()''', '''        if self.state == "login":
            self._poll_login()
        if getattr(self, "_store_sync_ids", None):
            ids = self._store_sync_ids
            self._store_sync_ids = None
            self._apply_entitlements(ids)''')

# opening the DLC store refreshes purchases
src = src.replace('''        elif action == "buy_dlc":''', '''        elif action == "buy_dlc":''')
src = src.replace('''        elif action == "help":''', '''        elif action == "help":''')

# locked entrance: kick a sync
src = src.replace('''        if not self._line_unlocked(line):
            self.toast = f"{line}号线是「地铁号线集合」DLC 内容 · 需在 DLC 商店购买"
            self.toast_timer = 3.2''', '''        if not self._line_unlocked(line):
            self._sync_store_purchases()
            self.toast = f"{line}号线需 DLC · 正在同步商店购买，稍后再按一次 E"
            self.toast_timer = 3.2''')

# F4 opens DLC and syncs
src = src.replace('''        elif key == K.F4:
            if self.state in ("play", "pause"):
                self.screens.open(ui.dlc_screen(self))
                self.state = "dlc"''', '''        elif key == K.F4:
            if self.state in ("play", "pause"):
                self._sync_store_purchases()
                self.screens.open(ui.dlc_screen(self))
                self.state = "dlc"''')

APP.write_text(src, encoding="utf-8")

# fake-library debug for testing
mp = ROOT / "src" / "main.py"
s = mp.read_text(encoding="utf-8")
if '"--fake-library"' not in s:
    s = s.replace('    parser.add_argument("--exit-test", action="store_true")',
                  '    parser.add_argument("--exit-test", action="store_true")\n'
                  '    parser.add_argument("--fake-library", default="")')
    s = s.replace('    app.CLI["exit_test"] = args.exit_test',
                  '    app.CLI["exit_test"] = args.exit_test\n'
                  '    app.CLI["fake_library"] = args.fake_library')
    mp.write_text(s, encoding="utf-8")
src = APP.read_text(encoding="utf-8")
src = src.replace('''        if CLI.get("line_shot"):''', '''        if CLI.get("fake_library"):
            self._apply_entitlements([x.strip() for x in CLI["fake_library"].split(",") if x.strip()])
        if CLI.get("line_shot"):''')
APP.write_text(src, encoding="utf-8")
print("store library sync added")
