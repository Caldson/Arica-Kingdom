import pathlib
p=pathlib.Path("src/arica/world.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''    for p in _small:
        for c in _compounds:''','''    for p in _small:
        if p.name.endswith("64站"):
            print("DBG64 start", p.x, p.z)
        for c in _compounds:''')
s=s.replace('''    return out


POIS = _pois()''','''    for p in _small:
        if p.name.endswith("64站"):
            print("DBG64 end", p.x, p.z)
    return out


POIS = _pois()''')
p.write_text(s,encoding="utf-8")
