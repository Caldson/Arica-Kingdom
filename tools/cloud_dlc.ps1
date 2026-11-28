import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
# login worker: also fetch cloud dlc
s = s.replace('''            data = api.login(user, pw)
            acct = data.get("account") or {}
            self.login["_result"] = ("ok", user, acct, data.get("token", ""))''','''            data = api.login(user, pw)
            acct = data.get("account") or {}
            cloud = None
            try:
                cloud = api.get_data("arica-kingdom")
            except Exception:
                cloud = None
            self.login["_result"] = ("ok", user, acct, data.get("token", ""), cloud)''')
s = s.replace('''        if res[0] == "ok":
            _, user, acct, token = res''','''        if res[0] == "ok":
            _, user, acct, token, cloud = res''')
s = s.replace('''            self.vtx_token = token
            self._load_save()''','''            self.vtx_token = token
            try:
                if isinstance(cloud, dict):
                    self.owned_dlc.update(cloud.get("dlc", []))
                elif isinstance(cloud, list):
                    self.owned_dlc.update(cloud)
                self._save_entitlements()
            except Exception:
                pass
            self._load_save()''')
# remember token from the DLC purchase login
s = s.replace('''            api = VTX("https://xsmmc.caldson.us.ci")
            api.login(user, pw)
            api.pay(price, "Arica Kingdom", desc, password=pw)''','''            api = VTX("https://xsmmc.caldson.us.ci")
            api.login(user, pw)
            self.vtx_token = api.token or ""
            api.pay(price, "Arica Kingdom", desc, password=pw)''')
# sync grants to the account
s = s.replace('''    def _grant_dlc(self, key):
        keys = [key]''','''    def _sync_dlc_cloud(self):
        if not self.vtx_token:
            return
        token = self.vtx_token
        payload = sorted(self.owned_dlc)

        def run():
            try:
                from . import vtx_sdk
                api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
                api.set_token(token)
                api.set_data("arica-kingdom", {"dlc": payload})
            except Exception:
                pass

        try:
            import threading
            threading.Thread(target=run, daemon=True).start()
        except Exception:
            pass

    def _grant_dlc(self, key):
        keys = [key]''')
s = s.replace('''        self.owned_dlc.update(keys)
        self._save_entitlements()''','''        self.owned_dlc.update(keys)
        self._save_entitlements()
        self._sync_dlc_cloud()''')
p.write_text(s, encoding="utf-8")
print("cloud dlc sync added")
