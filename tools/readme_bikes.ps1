import pathlib
p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace("38 座共享单车", "90 座共享单车（全部 24 小时）")
s = s.replace("共享单车（1.5$/分钟，有营业时间）", "共享单车（90 座，全部 24 小时，1.5$/分钟）")
if "90 座" not in s:
    s = s.replace("## 操作", "## 操作\n\n- 共享单车已扩到 90 座，全部 24 小时开放；站台/单车点都放宽了交互范围。")
p.write_text(s, encoding="utf-8")
print("readme ok")
