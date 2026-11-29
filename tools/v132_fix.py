import pathlib
p=pathlib.Path("src/arica/world.py"); s=p.read_text(encoding="utf-8")
# remove debug
s=s.replace('''    print("DECONF", len(_small), len(_compounds))\n''','')
s=s.replace('''        if p.name.endswith("64站"):
            print("DBG64 start", p.x, p.z)\n''','')
s=s.replace('''    for p in _small:
        if p.name.endswith("64站"):
            print("DBG64 end", p.x, p.z)\n''','')
# multi-pass deconflict
start = s.index("    # ---- deconflict:")
end = s.index("    return out", start)
new = '''    # ---- deconflict: keep small street furniture out of big landmarks --------
    _compounds = [p for p in out if p.kind == "compound"]
    _big = [p for p in out if p.kind in ("shop", "office", "vehicle", "university",
                                          "school", "plaza", "scenic")]
    _small = [p for p in out if p.kind in ("metro_entrance", "bus_stop", "bike")
              or (p.kind == "recycle" and p.data.get("small"))]
    for _pass in range(3):
        for p in _small:
            for c in _compounds:
                if abs(p.x - c.x) <= c.w * 0.5 + 3 and abs(p.z - c.z) <= c.d * 0.5 + 3:
                    p.z = c.z - c.d * 0.5 - 8.0
                    p.x = max(c.x - c.w * 0.5 + 4.0, min(c.x + c.w * 0.5 - 4.0, p.x))
            for b in _big:
                if abs(p.x - b.x) < b.w * 0.5 + 4 and abs(p.z - b.z) < b.d * 0.5 + 4:
                    dx, dz = p.x - b.x, p.z - b.z
                    if abs(dx) >= abs(dz):
                        p.x = b.x + (1 if dx >= 0 else -1) * (b.w * 0.5 + 5)
                    else:
                        p.z = b.z + (1 if dz >= 0 else -1) * (b.d * 0.5 + 5)
'''
s = s[:start] + new + s[end:]
p.write_text(s, encoding="utf-8")
print("multi-pass deconflict")
