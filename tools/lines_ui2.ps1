import pathlib
p = pathlib.Path("src/arica/ui.py")
s = p.read_text(encoding="utf-8")
if "def map_screen(app):" in s:
    start = s.index("def map_screen(app):")
    # map_screen is the last function
    s = s[:start] + '''def map_screen(app):
    rows = []
    for n in sorted(W.ALL_LINES):
        sts = [st.name for st in W.ALL_LINES[n]["stations"] if st.open]
        unlocked = (n == 1) or (getattr(app, "_line_unlocked", lambda x: False)(n))
        tag = "" if unlocked else "（DLC 未购买）"
        rows.append(f"{n}号线{tag}：" + " → ".join(sts))
    items = [{"label": "返回", "action": "close"}]
    return Screen("map", "地铁线路图", items, footer="Enter / Esc 返回",
                  detail="\\n".join(rows) + "\\n\\n票价 $1 · 6:00–22:00 · 2–6 号线需购买 DLC")
'''
    p.write_text(s, encoding="utf-8")
    print("map_screen rewritten")
p = pathlib.Path("src/arica/config.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        "where": "无",
        "desc": "2–6 号线全部地铁线路（暂未上架）",''','''        "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内",
        "desc": "一次解锁 2–6 号线全部线路，比单买省 250.00 VTX。",''')
for n in (2, 3, 4, 5, 6):
    s = s.replace(f'''{{"name": "{n}号线地铁", "price": "500.00", "original_price": "", "where": "无"''',
                  f'''{{"name": "{n}号线地铁", "price": "500.00", "original_price": "", "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内"''')
    s = s.replace(f'"desc": "{n}号线地铁"}}', f'"desc": "{n}号线地铁 · 独立解锁该线路"}}')
p.write_text(s, encoding="utf-8")
print("config patched")
