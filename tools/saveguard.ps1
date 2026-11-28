import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _on_close(self):
        try:
            if not CLI["shot"]:
                self._write_save(silent=True)''','''    def _on_close(self):
        try:
            if not CLI["shot"] and self.account:
                self._write_save(silent=True)''')
p.write_text(s, encoding="utf-8")
print("ok")
