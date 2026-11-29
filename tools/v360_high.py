import pathlib
p=pathlib.Path("src/arica/config.py"); s=p.read_text(encoding="utf-8")
i=s.find('"high": {'); j=s.find('    },', i)
block=s[i:j]
block=block.replace('"reflections": True,','"reflections": False,')
block=block.replace('"shadow_size": 2048,','"shadow_size": 1024,')
block=block.replace('"npc_count": 36,','"npc_count": 30,')
s=s[:i]+block+s[j:]
p.write_text(s,encoding="utf-8")
print("high tuned")
