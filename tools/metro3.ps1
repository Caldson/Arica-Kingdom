import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            score = d / r
            if score < best_score:
                best = poi
                best_score = score
                best["_anchor_d"] = d''','''            score = d / r
            if score < best_score:
                best = poi
                best_score = score
                best_anchor_d = d''')
s = s.replace('''        best = None
        best_score = 1e9
        facing''','''        best = None
        best_score = 1e9
        best_anchor_d = 1e9
        facing''')
s = s.replace('''            if best is None or bd < best_score * 4.0 - 0.3:''','''            if best is None or bd < best_anchor_d - 0.3:''')
p.write_text(s, encoding="utf-8")
print("ok")
