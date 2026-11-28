import pathlib
# ---- interiors: interactions for every ticket machine / gate
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.add_point(-8.5, -5.2, 2.2, "自动售票机 · 买票 ($1)", "metro_ticket")
        self.add_point(8.9, -5.0, 2.4, "闸机 · 刷票进站", "metro_gate")''','''        for i in range(4):
            self.add_point(-8.5 + i * 2.6, -5.2, 1.9, "自动售票机 · 买票 ($1)", "metro_ticket")
        for i in range(3):
            self.add_point(5.7 + i * 3.2, -5.0, 2.2, "闸机 · 刷票进站", "metro_gate")''')
p.write_text(s, encoding="utf-8")

# ---- app: station hall hint + world map label/compass tweaks
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            if self.mode == "interior":
                ui.text(self.interior_title, 20, 56, 15, (0.95, 0.92, 0.8, 0.95))''','''            if self.mode == "interior":
                ui.text(self.interior_title, 20, 56, 15, (0.95, 0.92, 0.8, 0.95))
                if getattr(self.interior, "kind", "") == "station":
                    hint = "① 左侧售票机买票 $1   ② 闸机   ③ 楼梯/电梯下站台"
                    tw = ui.measure(hint, 13)
                    ui.panel(20, 80, tw + 24, 30, (0.02, 0.03, 0.05, 0.65), 8)
                    ui.text(hint, 32, 88, 13, (0.85, 0.92, 1.0, 0.95), shadow=False)
                if getattr(self.interior, "kind", "") == "platform":
                    hint = "等列车进站 → 车门开启时按 E 上车"
                    tw = ui.measure(hint, 13)
                    ui.panel(20, 80, tw + 24, 30, (0.02, 0.03, 0.05, 0.65), 8)
                    ui.text(hint, 32, 88, 13, (0.85, 0.92, 1.0, 0.95), shadow=False)''')
# world map: station labels only in inset; add city labels + compass
s = s.replace('''                col = (0.35, 1.0, 0.55, 1.0) if st.open else (0.95, 0.62, 0.25, 1.0)
                ui.rect(sx - 4, sy - 4, 8, 8, col, 4)
                if detail:
                    ui.text(st.name, sx + 8, sy - 6, 10, (0.85, 0.92, 1.0, 0.95), shadow=False)''','''                col = (0.35, 1.0, 0.55, 1.0) if st.open else (0.95, 0.62, 0.25, 1.0)
                ui.rect(sx - 4, sy - 4, 8, 8, col, 4)
                if not detail:
                    ui.text(st.name, sx + 8, sy - 6, 9, (0.85, 0.92, 1.0, 0.95), shadow=False)''')
s = s.replace('''        paint(mx, my, size, HALF, True)
        paint(ix, iy, isize, 900.0, False)''','''        paint(mx, my, size, HALF, True)
        paint(ix, iy, isize, 900.0, False)
        # city callout + compass
        cxs, cys = to_screen(0.0, 0.0, mx, my, size, HALF)
        ui.text("城区（右侧放大）", cxs + 96, cys - 86, 10, (0.95, 0.88, 0.6, 0.95), shadow=False)
        ui.line(cxs + 92, cys - 80, cxs + 24, cys - 12, 1.2, (0.85, 0.78, 0.45, 0.7))
        ui.text("N", mx + size - 20, my + 12, 12, (0.85, 0.9, 1.0, 0.9), align="center", shadow=False)
        ui.line(mx + size - 20, my + 26, mx + size - 20, my + 46, 1.5, (0.85, 0.9, 1.0, 0.8))''')
p.write_text(s, encoding="utf-8")
print("ok")
