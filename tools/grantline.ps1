import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _line_unlocked(self, line):
        if line <= 1:
            return True''','''    def _line_unlocked(self, line):
        if line <= 1 or self.grant_all:
            return True''')
p.write_text(s, encoding="utf-8")
print("ok")
