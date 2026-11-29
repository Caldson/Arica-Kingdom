import pathlib
p=pathlib.Path("src/arica/config.py"); s=p.read_text(encoding="utf-8")
# low
s=s.replace('''        "render_scale": 0.5,
        "bloom": False,''','''        "render_scale": 0.45,
        "bloom": False,''',1)
# medium
s=s.replace('''        "render_scale": 0.9,
        "bloom": True,''','''        "render_scale": 0.85,
        "bloom": True,''',1)
s=s.replace('''        "npc_count": 22,
        "fps_cap": 300,''','''        "npc_count": 20,
        "fps_cap": 75,''',1)
# high
s=s.replace('''        "render_scale": 1.3,
        "bloom": True,''','''        "render_scale": 1.0,
        "bloom": True,''',1)
s=s.replace('''        "npc_count": 64,
        "fps_cap": 0,''','''        "npc_count": 36,
        "fps_cap": 200,''',1)
p.write_text(s,encoding="utf-8")
print("presets tuned")
