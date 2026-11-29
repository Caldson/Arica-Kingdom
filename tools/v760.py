import pathlib, json
# cities: global totals + proportional allocation
p=pathlib.Path("src/arica/cities.py"); s=p.read_text(encoding="utf-8")
if "TOTAL_POIS" not in s:
    s += '''

TOTAL_POIS = {"neighborhood": 9782, "school": 1267, "shop": 8723, "recycle": 17491}
TOTAL_AREA = total_area()

def district_counts(area):
    if area <= 0:
        return {k: 0 for k in TOTAL_POIS}
    return {k: max(0, round(v * area / TOTAL_AREA)) for k, v in TOTAL_POIS.items()}
'''
p.write_text(s,encoding="utf-8")

# interiors: accept counts
p=pathlib.Path("src/arica/interiors.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    def __init__(self, gfx, key, name, area_km2, rural=False):''','''    def __init__(self, gfx, key, name, area_km2, rural=False, counts=None):''')
s=s.replace('''        self.area = area_km2
        self.rural = rural''','''        self.area = area_km2
        self.rural = rural
        self.counts = counts or {}''')
s=s.replace('''        _n_nb = max(6, int(self.area * 0.6))
        _n_school = max(1, int(self.area / 45))
        _n_shop = max(4, int(self.area / 12))
        _n_rec = max(3, int(self.area / 14))
        self.poi_counts = {"neighborhood": _n_nb, "school": _n_school,
                           "shop": _n_shop, "recycle": _n_rec}''','''        _n_nb = self.counts.get("neighborhood", max(6, int(self.area * 0.6)))
        _n_school = self.counts.get("school", max(1, int(self.area / 45)))
        _n_shop = self.counts.get("shop", max(4, int(self.area / 12)))
        _n_rec = self.counts.get("recycle", max(3, int(self.area / 14)))
        self.poi_counts = {"neighborhood": _n_nb, "school": _n_school,
                           "shop": _n_shop, "recycle": _n_rec}''')
s=s.replace('''def build_district(gfx, key, name, area, rural=False):
    return DistrictInterior(gfx, key, name, area, rural)''','''def build_district(gfx, key, name, area, rural=False, counts=None):
    return DistrictInterior(gfx, key, name, area, rural, counts)''')
p.write_text(s,encoding="utf-8")

# app: pass counts; district minimap labels
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''        self._enter_room(interiors.build_district(self.gfx, f"{city_key}:{name}",
                         f"{city['name']}·{name}", area, rural),''','''        from . import cities as _C
        _counts = _C.district_counts(area)
        self._enter_room(interiors.build_district(self.gfx, f"{city_key}:{name}",
                         f"{city['name']}·{name}", area, rural, _counts),''')
# district minimap labels
s=s.replace('''            ui.text("地区地图", mx + 10, my + size - 16, 9, (0.7, 0.8, 0.95, 0.85), shadow=False)
            return''','''            _pp = getattr(self.interior, "points", []) or []
            _side = getattr(self.interior, "side", 1000.0)
            _ps = (size / 2 - 8) / max(1.0, _side * 0.5)
            _near = []
            for _pt in _pp:
                _dd = math.hypot(_pt.x - p.pos[0], _pt.z - p.pos[2])
                _near.append((_dd, _pt))
            _near.sort(key=lambda t: t[0])
            for _dd, _pt in _near[:14]:
                _sx = mx + size / 2 + (_pt.x - p.pos[0]) * _ps
                _sy = my + size / 2 - (_pt.z - p.pos[2]) * _ps
                if mx + 4 < _sx < mx + size - 4 and my + 16 < _sy < my + size - 18:
                    ui.rect(_sx - 1.5, _sy - 1.5, 3, 3, (0.95, 0.80, 0.35, 0.9), 1)
                    ui.text(_pt.label[:10], _sx + 3, _sy - 3, 7, (0.85, 0.9, 1.0, 0.85), shadow=False)
            ui.text("地区地图", mx + 10, my + size - 16, 9, (0.7, 0.8, 0.95, 0.85), shadow=False)
            return''')
p.write_text(s,encoding="utf-8")
print("7.6.0 labels/counts")
