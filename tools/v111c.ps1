import pathlib
p = pathlib.Path("src/arica/ui.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    bal = getattr(app, "vtx_balance", None)
    bal_text = "检测中…" if bal is None else f"{bal:.2f} VTX"''','''    bal = getattr(app, "vtx_balance", None)
    if not getattr(app, "vtx_token", ""):
        bal_text = "未登录 VTX，无法检测"
    else:
        bal_text = "检测中…" if bal is None else f"{bal:.2f} VTX"''')
p.write_text(s, encoding="utf-8")
print("ok")
