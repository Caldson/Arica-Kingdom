import pathlib
p=pathlib.Path("src/arica/config.py"); s=p.read_text(encoding="utf-8")
i=s.find('"high": {'); j=s.find('    },', i)
block=s[i:j]
for a,b in (('"radius": 600.0,','"radius": 300.0,'),('"detail_radius": 260.0,','"detail_radius": 200.0,'),
            ('"npc_count": 16,','"npc_count": 8,'),('"density": 1.0,','"density": 0.7,'),
            ('"bloom": True,','"bloom": False,'),('"render_scale": 0.65,','"render_scale": 0.7,')):
    block=block.replace(a,b)
s=s[:i]+block+s[j:]
p.write_text(s,encoding="utf-8")
print("high v6")
