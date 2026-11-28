import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            ui.text("TEST 开始", 80, 350, 26, (0, 1, 0, 1), shadow=False)''','''            ui.text("TEST 开始", 80, 350, 26, (0, 1, 0, 1), shadow=False)
            if self.frames == 5:
                for i in range(ui.text_n):
                    col = ui.text_arr["color"][i]
                    if col[1] > 0.9 and col[0] < 0.1:
                        print("GREEN", [round(float(v), 1) for v in ui.text_arr["rect"][i]],
                              [round(float(v), 3) for v in ui.text_arr["uv"][i]])''')
p.write_text(s, encoding="utf-8")
print("ok")
