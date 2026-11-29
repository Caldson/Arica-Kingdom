import pathlib
p=pathlib.Path("src/arica/config.py"); s=p.read_text(encoding="utf-8")
i=s.find('"high": {'); j=s.find('    },', i)
block=s[i:j]
block=block.replace('"render_scale": 0.75,','"render_scale": 0.65,')
block=block.replace('"density": 1.35,','"density": 1.0,')
s=s[:i]+block+s[j:]
p.write_text(s,encoding="utf-8")
print("high v5")
