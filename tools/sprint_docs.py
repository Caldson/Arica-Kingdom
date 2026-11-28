# -*- coding: utf-8 -*-
"""Help/README text for sprint controls."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "src" / "arica" / "app.py"

src = APP.read_text(encoding="utf-8")
src = src.replace('"WASD 移动 · 鼠标 视角 · Shift 冲刺 · Space 跳跃"',
                  '"WASD 移动 · 鼠标 视角 · 双击 W / 按住 Ctrl 助跑（Shift 也行） · Space 跳跃"')
APP.write_text(src, encoding="utf-8")

readme = ROOT / "README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("| Shift / Space | 冲刺 / 跳跃 |",
              "| W（连按两次）/ Ctrl | 助跑（Shift 也可） |\n| Space | 跳跃 |")
s = s.replace("- **WASD 移动**", "- **WASD 移动 / 助跑**")
if "双击 W" not in s:
    s = s.replace("## 操作", "## 操作\n\n双击 W 或按住 Ctrl 助跑（Shift 也可），松开 W 停止助跑。")
readme.write_text(s, encoding="utf-8")
print("docs updated")
