import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")

# build interaction anchors once
s = s.replace('''        self.nearby = None
        self.prompt = ""''','''        self.nearby = None
        self.prompt = ""
        self._interact_points = self._build_interact_points()''')

s = s.replace('''    # ------------------------------------------------------------------ world
    def colliders_at(self, pos, radius=42.0):''','''    def _build_interact_points(self):
        """Street-level interaction anchors: doors, gates, kiosks (world metres)."""
        pts = []
        for poi in W.POIS:
            x, z = W.W(poi.x), W.W(poi.z)
            kind = poi.kind
            radius = 4.0
            if kind == "shop":
                shop = poi.data.get("shop")
                d = W.W(shop.d) if shop else W.W(poi.d)
                z = z - d * 0.5 - 2.2
                radius = 4.2
            elif kind == "metro_entrance":
                radius = 6.0
            elif kind == "bike":
                radius = 3.2
            elif kind == "compound":
                z = z - W.W(poi.d) * 0.5 - 2.0
                radius = 7.0
            elif kind == "office":
                z = z - W.W(poi.d) * 0.5 - 1.6
                radius = 4.0
            elif kind == "recruitment":
                radius = 3.8
            elif kind == "construction":
                z = z - W.W(poi.d) * 0.5 - 2.4
                radius = 6.0
            elif kind == "recycle":
                radius = 6.5
            elif kind in ("park", "plaza", "scenic", "university", "school"):
                radius = max(12.0, min(45.0, max(W.W(poi.w), W.W(poi.d)) * 0.35))
            pts.append((x, z, radius, poi))
        return pts

    # ------------------------------------------------------------------ world
    def colliders_at(self, pos, radius=42.0):''')

# replace find_interaction POI scan
start = s.index("    def find_interaction(self, colliders):")
end = s.index("    def find_metro(self):") if "def find_metro" in s else s.index("    def find_interior_interaction(self):")
new = '''    def find_interaction(self, colliders):
        p = self.player
        best = None
        best_score = 1e9
        facing = np.array([math.sin(p.cam_yaw), math.cos(p.cam_yaw)], F32)
        for (ax, az, r, poi) in self._interact_points:
            dx = ax - p.pos[0]
            dz = az - p.pos[2]
            d = math.hypot(dx, dz)
            if d > r or d < 0.05:
                continue
            dot = (dx * facing[0] + dz * facing[1]) / d
            if dot < 0.15:
                continue
            score = d / r
            if score < best_score:
                best = poi
                best_score = score
                best["_anchor_d"] = d
        bottle = self.bottles.nearest(p.pos) if self.mode == "city" else None
        if bottle is not None:
            bd = math.hypot(bottle[1] - p.pos[0], bottle[2] - p.pos[2])
            if best is None or bd < best_score * 4.0 - 0.3:
                self.near_bottle = bottle
                self.nearby = None
                self.prompt = f"[E] 拾取 空瓶子（{self.inventory.bottle_count()}）"
                return
        self.near_bottle = None
        self.nearby = best
        if best is None:
            self.prompt = ""
            return
        k = best.kind
        labels = {
            "shop": f"[E] 进入 {best.name}",
            "metro_entrance": f"[E] 进入 {best.data.get('station', '')}",
            "bike": "[E] 租用共享单车 · 1.5$/分钟",
            "office": "[E] 东河物业 · 购房 $100",
            "compound": f"[E] {best.name}",
            "recruitment": "[E] 超市宣传员招募 · 5$/5分钟",
            "construction": f"[E] {best.name} · 施工告示",
            "park": f"[E] {best.name}",
            "plaza": f"[E] {best.name}",
            "scenic": f"[E] {best.name}",
            "university": f"[E] {best.name}",
            "school": f"[E] {best.name}",
            "recycle": f"[E] {best.name} · 出售空瓶子",
        }
        self.prompt = labels.get(k, f"[E] {best.name}")

'''
s = s[:start] + new + s[end:]
p.write_text(s, encoding="utf-8")
print("ok")
