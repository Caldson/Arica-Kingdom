import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('self.metro.trains[("三奇站", 1)] = metro_mod.Train("三奇站", 1)', 'self.metro.trains[(1, "三奇站")] = metro_mod.Train("三奇站", 1)')
s = s.replace('self.metro.trains[("三奇站", 1)] = metro_mod.Train("三奇站", 1, 1)', 'self.metro.trains[(1, "三奇站")] = metro_mod.Train("三奇站", 1, 1)')
s = s.replace('self.metro.trains[(_st.name, _n)] = metro_mod.Train(_st.name, _n)', 'self.metro.trains[(_n, _st.name)] = metro_mod.Train(_st.name, _n)')
s = s.replace('self.metro.trains[(st, self.current_line)] = metro_mod.Train(st, self.current_line)', 'self.metro.trains[(self.current_line, st)] = metro_mod.Train(st, self.current_line)')
p.write_text(s, encoding="utf-8")
print("keys fixed")
