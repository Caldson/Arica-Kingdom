import pathlib, re
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
# 1) fix VTX pay name (1-20 chars required)
s = s.replace("api.pay(price, \"Arica Kingdom\", desc, password=pw)",
              "api.pay(price, \"Arica Kingdom\", desc, name=(user or \"player\")[:20], password=pw)")
# 2) stronger entitlement matching (bundle ids / nested entries)
s = s.replace('''    def _apply_entitlements(self, ids):
        added = []
        for iid in ids or []:
            if not iid or iid not in config.DLC:
                continue''','''    def _apply_entitlements(self, ids):
        added = []
        known = set(config.DLC)
        for raw in ids or []:
            iid = str(raw or "")
            if isinstance(raw, dict):
                iid = str(raw.get("id") or raw.get("productId") or raw.get("itemId") or "")
            if iid not in config.DLC:
                # tolerate store ids like .../arica-kingdom-dlc-metro-2 or with suffixes
                for cand in known:
                    if cand in iid:
                        iid = cand
                        break
                else:
                    continue''')
# per-compound property fields
s = s.replace('''        self.house_owned = False''','''        self.house_owned = False
        self.house_name = ""
        self.property_target = "东河小区"''', 1)
# compound interaction: every compound has its own property counter
s = s.replace('''        elif kind == "compound":
            if poi.name == "东河小区" and self.house_owned:
                self._enter_home()
            elif poi.name == "东河小区":
                self.screens.open(ui.property_screen(self))
                self.state = "property"
            else:
                self.toast = f"{poi.name} · 住宅区"
                self.toast_timer = 2.0''','''        elif kind == "compound":
            self.property_target = poi.name
            if self.house_owned and (not self.house_name or self.house_name == poi.name):
                self._enter_home()
            else:
                self.screens.open(ui.property_screen(self))
                self.state = "property"''')
# buy house uses selected compound
s = s.replace('''            self.house_owned = True
            self._write_save(silent=True)''','''            self.house_owned = True
            self.house_name = self.property_target
            self._write_save(silent=True)''')
# save/load house name
s = s.replace('''            "house": bool(self.house_owned),''','''            "house": bool(self.house_owned),
            "house_name": self.house_name,''')
s = s.replace('''                self.house_owned = bool(data.get("house", False))''','''                self.house_owned = bool(data.get("house", False))
                self.house_name = str(data.get("house_name", "") or "")''')
# compound prompt shows property
s = s.replace('''            if best.name == "东河小区":
                self.prompt = "[E] 东河小区 · 回家" if self.house_owned else "[E] 东河小区 · 购房 $100"''','''            if self.house_owned and (not self.house_name or self.house_name == best.name):
                self.prompt = "[E] %s · 回家" % best.name
            else:
                self.prompt = "[E] %s · 物业购房 $100" % best.name''')
p.write_text(s, encoding="utf-8")

# property screen title per compound
p = pathlib.Path("src/arica/ui.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''def property_screen(app):
    owned = app.house_owned
    items = [
        {"label": "东河小区 · 一居室", "sub": "东河小区 57,37 · 可睡觉存档、储物",
         "price": "$100.00" if not owned else "已拥有", "action": "buy_house", "disabled": owned},''','''def property_screen(app):
    owned = app.house_owned
    target = getattr(app, "property_target", "东河小区") or "东河小区"
    items = [
        {"label": f"{target} · 一居室", "sub": f"{target} 物业 · 可睡觉存档、储物",
         "price": "$100.00" if not owned else "已拥有", "action": "buy_house", "disabled": owned},''')
s = s.replace('''    return Screen("property", "东河物业", items, footer="↑↓ 选择   Enter 确认   Esc 离开",
                  detail="花 $100 就能在东河小区买一套房子，有了房子，可以回去睡觉并保存进度。")''','''    return Screen("property", f"{target} · 物业", items, footer="↑↓ 选择   Enter 确认   Esc 离开",
                  detail=f"花 $100 在{target}买一套房子，有了房子可以回家睡觉并保存进度。")''')
p.write_text(s, encoding="utf-8")
print("bugs/property patched")
