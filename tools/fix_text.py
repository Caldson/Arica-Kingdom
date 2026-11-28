# -*- coding: utf-8 -*-
"""Repair the 0.2.0 interaction block and detect mojibake in source files."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"


def build_points_method():
    return '''    def _build_interact_points(self):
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

'''


def find_interaction():
    return '''    def find_interaction(self, colliders):
        p = self.player
        best = None
        best_score = 1e9
        best_anchor_d = 1e9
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
                best_anchor_d = d
        bottle = self.bottles.nearest(p.pos) if self.mode == "city" else None
        if bottle is not None:
            bd = math.hypot(bottle[1] - p.pos[0], bottle[2] - p.pos[2])
            if best is None or bd < best_anchor_d - 0.3:
                self.near_bottle = bottle
                self.nearby = None
                self.prompt = "[E] 拾取 空瓶子（%d）" % self.inventory.bottle_count()
                return
        self.near_bottle = None
        self.nearby = best
        if best is None:
            self.prompt = ""
            return
        k = best.kind
        labels = {
            "shop": "[E] 进入 %s" % best.name,
            "metro_entrance": "[E] 进入 %s" % best.data.get("station", ""),
            "bike": "[E] 租用共享单车 · 1.5$/分钟",
            "office": "[E] 东河物业 · 购房 $100",
            "compound": "[E] %s" % best.name,
            "recruitment": "[E] 超市宣传员招募 · 5$/5分钟",
            "construction": "[E] %s · 施工告示" % best.name,
            "park": "[E] %s" % best.name,
            "plaza": "[E] %s" % best.name,
            "scenic": "[E] %s" % best.name,
            "university": "[E] %s" % best.name,
            "school": "[E] %s" % best.name,
            "recycle": "[E] %s · 出售空瓶子" % best.name,
        }
        self.prompt = labels.get(k, "[E] %s" % best.name)

'''


def main():
    src = APP.read_text(encoding="utf-8")
    # 1. insert build points method before colliders_at
    if "_build_interact_points(self)" not in src:
        src = src.replace("    def colliders_at(self, pos, radius=42.0):",
                          build_points_method() + "    def colliders_at(self, pos, radius=42.0):")
        print("inserted _build_interact_points")
    # 2. replace find_interaction block
    start = src.index("    def find_interaction(self, colliders):")
    end = src.index("    def find_interior_interaction(self):")
    src = src[:start] + find_interaction() + src[end:]
    print("rewrote find_interaction")
    APP.write_text(src, encoding="utf-8")

    # 3. report suspicious characters in every source file
    suspicious = re.compile(r"[\u0080-\u00ff\u0100-\u02ff\u0370-\u04ff\ufffd]")
    bad = []
    for p in (ROOT / "src").rglob("*.py"):
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if suspicious.search(line):
                bad.append((p.name, i, line.strip()[:90]))
    print("suspicious lines:", len(bad))
    for row in bad[:60]:
        print(row)


if __name__ == "__main__":
    main()
