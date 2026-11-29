import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            if self.frames == 5:
                self.state = "title"
                self.playing = False
                self.screens.open(ui.title_screen(self))''','''            if self.frames == 5:
                self.state = "title"
                self.screens.open(ui.title_screen(self))''')
p.write_text(s,encoding="utf-8")
print("ok")
