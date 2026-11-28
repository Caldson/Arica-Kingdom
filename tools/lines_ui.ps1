import pathlib
p = pathlib.Path("src/arica/ui.py")
s = p.read_text(encoding="utf-8")
start = s.index("def ticket_screen(app):")
end = s.index("def recycle_screen(app):")
new = '''def ticket_screen(app):
    line = getattr(app, "current_line", 1)
    sts = [st.name for st in W.ALL_LINES.get(line, W.ALL_LINES[1])["stations"] if st.open]
    here = getattr(app, "current_station", "") or "-"
    items = [
        {"label": f"{line}号线单程票", "sub": f"当前站 {here} · $1.00", "price": "$1.00", "action": "buy_ticket"},
        {"label": f"查看{line}号线线路图", "action": "metro_map"},
        {"label": "离开", "action": "close"},
    ]
    return Screen("ticket", f"{line}号线 · 自动售票机", items,
                  footer="↑↓ 选择   Enter 确认   Esc 返回",
                  detail=f"{line}号线：" + " → ".join(sts) + "\\n票价 $1 · 首末班 6:00–22:00")


'''
s = s[:start] + new + s[end:]
start = s.index("def map_screen(app):")
end = s.index("def ", start + 10)
new = '''def map_screen(app):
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
s = s[:start] + new + s[end:]
p.write_text(s, encoding="utf-8")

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
print("ui + config metro DLC ready")
