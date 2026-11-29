import pathlib
p = pathlib.Path("src/arica/world.py")
s = p.read_text(encoding="utf-8")
s = s.replace('POI("office", "东河物业·伊甸路", 40, 10, 8, 7, 0, {})',
              'POI("office", "东河物业·伊甸路", 57, 9, 8, 7, 0, {})')
p.write_text(s, encoding="utf-8")
print("office at compound gate")
