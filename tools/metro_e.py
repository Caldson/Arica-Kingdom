# -*- coding: utf-8 -*-
"""0.3.0: E works anywhere on the platform; hall gets a central stairs shortcut."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
INT = ROOT / "src" / "arica" / "interiors.py"
APP = ROOT / "src" / "arica" / "app.py"

# --- hall: central shortcut + wider gate radius
src = INT.read_text(encoding="utf-8")
src = src.replace('''        for i in range(3):
            self.add_point(5.7 + i * 3.2, -5.0, 2.2, "闸机 · 刷票进站", "metro_gate")''', '''        for i in range(3):
            self.add_point(5.7 + i * 3.2, -5.0, 3.6, "闸机 · 刷票进站", "metro_gate")
        self.add_point(0.0, 0.6, 8.0, "下到站台 · 需先买票", "metro_stairs", to="platform")''')
INT.write_text(src, encoding="utf-8")

# --- app: platform E fallback (board from anywhere)
src = APP.read_text(encoding="utf-8")
src = src.replace('''        it = self.interior.nearest(p.pos)
        self.nearby_interior = it''', '''        it = self.interior.nearest(p.pos)
        if it is None and getattr(self.interior, "kind", "") == "platform":
            # standing anywhere on the platform: E still boards when a train is in
            it = {"action": "metro_wait", "label": "候车", "x": 0.0, "z": 0.0, "r": 999.0}
        self.nearby_interior = it''')
APP.write_text(src, encoding="utf-8")
print("metro E fallback ready")
