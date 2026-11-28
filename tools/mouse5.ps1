import pathlib
p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace('''| F11 | 全屏 / 退回窗口 |''','''| F11 | 全屏 / 退回窗口 |
| F10 | 显示 / 隐藏鼠标（默认隐藏；显示时可点 UI，视角不跟随鼠标） |''')
s = s.replace('''- **分辨率与全屏**：''','''- **鼠标**：默认隐藏并锁定视角（独占鼠标）；F10 切换为可见，可见时鼠标可自由移动、点击菜单，但不再转动镜头。
- **分辨率与全屏**：''')
p.write_text(s, encoding="utf-8")
print("ok")
