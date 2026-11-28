import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if self.fade > 0:
            a = min(1.0, self.fade)''','''        if self.fade > 0 and not CLI["shot"]:
            a = min(1.0, self.fade)''')
s = s.replace('''        self.mode = "interior"
        self.fade = 0.7
        self.screens.close()''','''        self.mode = "interior"
        self.fade = 0.0 if CLI["shot"] else 0.7
        self.screens.close()''')
s = s.replace('''        self.train_ride = None
        self.fade = 0.7
        self.state = "play"''','''        self.train_ride = None
        self.fade = 0.0 if CLI["shot"] else 0.7
        self.state = "play"''')
p.write_text(s, encoding="utf-8")
print("ok")
