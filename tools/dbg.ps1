import pathlib
p=pathlib.Path("src/arica/world.py"); s=p.read_text(encoding="utf-8")
s=s.replace('    _small = [p for p in out if p.kind in ("metro_entrance", "bus_stop", "bike")',
            '    _small = [p for p in out if p.kind in ("metro_entrance", "bus_stop", "bike")')
s=s.replace('    for p in _small:\n        for c in _compounds:', '    print("DECONF", len(_small), len(_compounds))\n    for p in _small:\n        for c in _compounds:')
p.write_text(s,encoding="utf-8")
