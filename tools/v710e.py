import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
bad='''                self.vehicle_battery = 100.0
        self.preset_radius = 200.0
        self.fullscreen = False
        self.font_size_label = "默认"
        self.gui_scale_label = "100%"
        self.checkpoint_pass = False
                self._write_save(silent=True)'''
good='''                self.vehicle_battery = 100.0
                self._write_save(silent=True)'''
if bad not in s: raise SystemExit("pattern missing")
s=s.replace(bad,good)
p.write_text(s,encoding="utf-8")
print("fixed")
