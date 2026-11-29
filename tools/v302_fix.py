import pathlib
p=pathlib.Path("src/arica/actors.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            import datetime as _dt
                        _monday = _dt.date.today().weekday() == 0
                        self.students.append(StudentState(gx, gz, tx, tz,
                                                          random.choice(UNIFORMS) if _monday else random.choice(SHIRTS)))''','''            import datetime as _dt
            _monday = _dt.date.today().weekday() == 0
            self.students.append(StudentState(gx, gz, tx, tz,
                                              random.choice(UNIFORMS) if _monday else random.choice(SHIRTS)))''')
p.write_text(s,encoding="utf-8")
print("fixed")
