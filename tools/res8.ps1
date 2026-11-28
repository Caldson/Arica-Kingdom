import pathlib
p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace('''| F1 | 帮助 |''','''| F1 | 帮助 |
| F11 | 全屏 / 退回窗口 |''')
s = s.replace('''- **登录与存档**：''','''- **分辨率与全屏**：界面按 1280×720 虚拟画布排版，再按实际帧缓冲等比缩放（含上下/左右留边），
  1024×600 到 4K 都不会错位或被裁切；F11 切换全屏；窗口最大化/拖动缩放实时适配；
  内部渲染分辨率上限 3200 px，避免 4K + 1.3× 超采样把显存打爆。
- **登录与存档**：''')
p.write_text(s, encoding="utf-8")
print("ok")
