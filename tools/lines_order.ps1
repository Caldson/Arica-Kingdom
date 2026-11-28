import pathlib
p = pathlib.Path("src/arica/world.py")
s = p.read_text(encoding="utf-8")
start = s.index("LINE1_STATIONS = [")
end = s.index("# ------------------------------------------------------------------ blocks")
block = s[start:end]
s = s[:start] + s[end:]
anchor = "def _pois() -> list:"
s = s.replace(anchor, block + "\n" + anchor, 1)
p.write_text(s, encoding="utf-8")
print("moved metro data before _pois")
