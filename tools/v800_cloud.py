import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
# fields
s=s.replace('''        self.checkpoint_pass = False''','''        self.checkpoint_pass = False
        self._saved_at = ""
        self._cloud_push_at = 0.0
        self._cloud_busy = False
        self._cloud_inbox = None''')
# login cloud handling
s=s.replace('''            try:
                if isinstance(cloud, dict):
                    self.owned_dlc.update(cloud.get("dlc", []))
                elif isinstance(cloud, list):
                    self.owned_dlc.update(cloud)
                self._save_entitlements()
            except Exception:
                pass
            self._apply_entitlements(library)
            self._load_save()''','''            _gd = {}
            if isinstance(cloud, dict):
                _gd = cloud.get("gameData") if isinstance(cloud.get("gameData"), dict) else {}
                try:
                    self.owned_dlc.update(_gd.get("dlc", []))
                    self._save_entitlements()
                except Exception:
                    pass
            self._apply_entitlements(library)
            self._load_save()
            _cs = _gd.get("save")
            if isinstance(_cs, dict) and str(_cs.get("saved_at", "")) > str(self._saved_at or ""):
                try:
                    self._apply_save_dict(_cs)
                    self.toast = "已同步云端存档（比本地新）"
                except Exception as exc:
                    print("cloud apply failed", exc)
            else:
                self._cloud_push(force=True)''')
# load tracks saved_at
s=s.replace('''                self.house_name = str(data.get("house_name", "") or "")''','''                self.house_name = str(data.get("house_name", "") or "")
                self._saved_at = str(data.get("saved_at", "") or "")''')
# apply save dict helper + cloud push before _write_save
s=s.replace('''    def _write_save(self, silent=False):''','''    def _apply_save_dict(self, d):
        self.money = float(d.get("money", self.money))
        self.player.money = self.money
        self.hp = float(d.get("hp", self.hp))
        self.player.hp = self.hp
        self.hunger = float(d.get("hunger", self.hunger))
        self.player.hunger = self.hunger
        self.house_owned = bool(d.get("house", self.house_owned))
        self.house_name = str(d.get("house_name", self.house_name) or "")
        _veh = d.get("vehicle")
        if isinstance(_veh, dict) and _veh.get("name"):
            self.vehicle = {"name": str(_veh.get("name", "")),
                            "speed": float(_veh.get("speed", 1.0)),
                            "price": float(_veh.get("price", 0.0))}
        self.vehicle_battery = max(0.0, min(100.0, float(d.get("battery", 100.0))))
        try:
            self.owned_dlc.update([str(x) for x in (d.get("dlc") or [])])
        except Exception:
            pass
        _pos = d.get("pos")
        if isinstance(_pos, list) and len(_pos) >= 2:
            self.player.pos = np.array([W.W(float(_pos[0])), 0.0, W.W(float(_pos[1]))], F32)
            self.return_pos = None
        self.player.yaw = float(d.get("yaw", self.player.yaw))
        try:
            self.inventory.load_save(d.get("inv") or {})
        except Exception:
            pass
        self.ticket = bool(d.get("ticket", self.ticket))
        self.resort_ticket = bool(d.get("resort_ticket", self.resort_ticket))
        self.resort_hotel_days = int(d.get("resort_hotel_days", self.resort_hotel_days))
        self._saved_at = str(d.get("saved_at", "") or "")
        self._write_save(silent=True)

    def _cloud_payload(self):
        pos = self.player.pos if self.mode == "city" or self.return_pos is None else self.return_pos
        return {
            "version": config.GAME_VERSION,
            "saved_at": self._saved_at or time.strftime("%Y-%m-%d %H:%M:%S"),
            "money": round(float(self.player.money), 2),
            "hp": round(float(self.player.hp), 2),
            "hunger": round(float(self.player.hunger), 2),
            "house": bool(self.house_owned),
            "house_name": self.house_name,
            "vehicle": self.vehicle,
            "battery": round(float(getattr(self, "vehicle_battery", 100.0)), 1),
            "dlc": sorted(self.owned_dlc)[:60],
            "pos": [round(float(pos[0]) / W.S, 2), round(float(pos[2]) / W.S, 2)],
            "yaw": round(float(self.player.yaw), 3),
            "inv": self.inventory.to_save(),
            "ticket": bool(self.ticket),
            "resort_ticket": bool(self.resort_ticket),
            "resort_hotel_days": int(self.resort_hotel_days),
        }

    def _cloud_push(self, force=False):
        if getattr(self, "guest", False) or not getattr(self, "vtx_token", "") or self._cloud_busy:
            return
        if not force and time.time() - self._cloud_push_at < 8.0:
            return
        self._cloud_push_at = time.time()
        self._cloud_busy = True
        payload = self._cloud_payload()
        token = self.vtx_token

        def run():
            try:
                from . import vtx_sdk
                api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
                api.set_token(token)
                api.set_data("arica-kingdom", {"save": payload, "dlc": payload.get("dlc", [])})
            except Exception as exc:
                print("cloud push failed", exc)
            finally:
                self._cloud_busy = False

        import threading as _th
        _th.Thread(target=run, daemon=True).start()

    def _write_save(self, silent=False):''')
# write sets saved_at & pushes
s=s.replace('''        data = {
            "version": config.GAME_VERSION,
            "account": self.account or "",
            "saved_at": time.strftime("%Y-%m-%d %H:%M:%S"),''','''        _stamp = time.strftime("%Y-%m-%d %H:%M:%S")
        self._saved_at = _stamp
        data = {
            "version": config.GAME_VERSION,
            "account": self.account or "",
            "saved_at": _stamp,''')
p.write_text(s,encoding="utf-8")
print("cloud save wired")
