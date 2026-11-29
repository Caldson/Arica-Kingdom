import pathlib
p = pathlib.Path("src/arica/world.py")
s = p.read_text(encoding="utf-8")
s = s.replace('out.append(POI("office", "东河物业", 40, 56, 8, 7, 0, {}))',
              'out.append(POI("office", "东河物业·伊甸路", 40, 10, 8, 7, 0, {}))')
p.write_text(s, encoding="utf-8")
print("office moved")
