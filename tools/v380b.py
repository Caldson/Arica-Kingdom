import pathlib
p=pathlib.Path("src/arica/traffic.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''                        if (k + t_idx) % 2 == 0:
                            self._add(m @ tx(px, 1.7, 0.0) @ sc(0.5, 0.7, 1.8), (0.9, 0.75, 0.6))''','''                        if (k + t_idx) % 2 == 0:
                            for side in (-1, 1):
                                self._add(m @ tx(px, 1.72, side * 1.31) @ sc(0.34, 0.5, 0.18),
                                          (0.92, 0.78, 0.62))''')
p.write_text(s,encoding="utf-8")
print("passengers visible")
