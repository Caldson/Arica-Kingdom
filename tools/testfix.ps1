import pathlib
p = pathlib.Path("tools/test_save.py")
s = p.read_text(encoding="utf-8")
s = s.replace("    f.account = \"tester\"", "    f.account = \"tester\"\n    f.money = 100.0\n    f.hp = 100.0\n    f.hunger = 100.0")
p.write_text(s, encoding="utf-8")
print("ok")
