import pathlib
p=pathlib.Path("README.md"); s=p.read_text(encoding="utf-8")
s=s.replace("dist_new\\Arica Kingdom.exe","dist\\Arica Kingdom.exe")
p.write_text(s,encoding="utf-8")
print("canonical dist")
