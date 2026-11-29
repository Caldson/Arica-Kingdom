import pathlib
p=pathlib.Path("src/arica/config.py"); s=p.read_text(encoding="utf-8")
i=s.find('"high": {'); j=s.find('    },', i)
block=s[i:j]
block=block.replace('"radius": 2000.0,','"radius": 600.0,')
block=block.replace('"detail_radius": 300.0,','"detail_radius": 260.0,')
block=block.replace('"render_scale": 0.85,','"render_scale": 0.8,')
block=block.replace('"npc_count": 18,','"npc_count": 16,')
s=s[:i]+block+s[j:]
p.write_text(s,encoding="utf-8")
print("high v3")
