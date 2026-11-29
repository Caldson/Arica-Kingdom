import pathlib
p=pathlib.Path("src/arica/config.py"); s=p.read_text(encoding="utf-8")
i=s.find('"high": {'); j=s.find('    },', i)
block=s[i:j]
block=block.replace('"render_scale": 1.0,','"render_scale": 0.85,')
block=block.replace('"shadow_size": 1024,','"shadow_size": 512,')
block=block.replace('"npc_count": 30,','"npc_count": 18,')
block=block.replace('"detail_radius": 480.0,','"detail_radius": 300.0,')
s=s[:i]+block+s[j:]
p.write_text(s,encoding="utf-8")
print("high v2")
