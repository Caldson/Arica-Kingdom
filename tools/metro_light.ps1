import pathlib
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        # tracks glow
        b.glow_i(0, 0.1, -4.0, w, 4.0, (0.6, 0.7, 1.0), 0.18)''','''        # tracks glow
        b.glow_i(0, 0.1, -4.0, w, 4.0, (0.6, 0.7, 1.0), 0.18)
        # platform lighting + brighter deck
        b.box_i(0, 0.03, 0, w, 0.02, d - 2.0, (0.58, 0.58, 0.55))
        for i in range(8):
            b.box_i(-45 + i * 13.0, 4.82, 0, 7.0, 0.08, 3.2, (1.0, 0.95, 0.80), emissive=0.95)
        for i in range(6):
            b.box_i(-45 + i * 18.0, 0.10, 2.2, 1.2, 0.10, 0.5, (0.95, 0.82, 0.20), emissive=0.7)''')
s = s.replace('''        # stairs down (west side)''','''        # wayfinding arrows to the platform
        for ax in (-13.0, 12.0):
            b.box_i(ax, 0.03, 3.4, 0.45, 0.03, 2.0, (0.95, 0.82, 0.20), emissive=0.7)
            b.box_i(ax, 0.03, 2.1, 1.5, 0.03, 0.7, (0.95, 0.82, 0.20), emissive=0.7)
        # glowing "down to platform" boards
        for bx in (-13.0, 12.0):
            b.box_i(bx, 3.55, 4.6, 3.2, 0.55, 0.10, (0.10, 0.45, 0.85), emissive=0.8)
        # stairs down (west side)''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace("买票后过闸机/走楼梯下站台，站台等车、车门开启后按 E 上车。", "买票后**闸机直接下站台**（楼梯/电梯也可以）；站台会看到进站列车，车门开启后按 E 上车。")
p.write_text(s, encoding="utf-8")
print("ok")
