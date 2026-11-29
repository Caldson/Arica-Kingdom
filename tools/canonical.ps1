import pathlib
p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace("dist_new\\Arica Kingdom.exe", "dist\\Arica Kingdom.exe")
if "唯一的游戏程序" not in s:
    s = s.replace("## 运行与登录", "## 运行与登录\n\n> **唯一的游戏程序：`dist\\Arica Kingdom.exe`**（不要再找 dist_new / dist2，已删除）。桌面快捷方式 `Arica Kingdom 1.3.0` 指向它。")
p.write_text(s, encoding="utf-8")
print("readme canonical")
