# -*- coding: utf-8 -*-
"""Version bump 0.2.0v -> 0.3.0v and an E-key verification hook."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# config
cfg = ROOT / "src" / "arica" / "config.py"
s = cfg.read_text(encoding="utf-8")
s = s.replace('GAME_VERSION = "0.2.0v"', 'GAME_VERSION = "0.3.0v"')
s = s.replace("SAVE_VERSION = 2", "SAVE_VERSION = 3")
cfg.write_text(s, encoding="utf-8")

# version resource
vi = ROOT / "build" / "version_info.txt"
s = vi.read_text(encoding="utf-8", errors="replace")
s = s.replace("0.2.0.0", "0.3.0.0").replace("0.2.0v", "0.3.0v").replace("0, 2, 0, 0", "0, 3, 0, 0")
vi.write_text(s, encoding="utf-8")

# README
rd = ROOT / "README.md"
s = rd.read_text(encoding="utf-8")
s = s.replace("0.2.0v", "0.3.0v").replace("0.2.0", "0.3.0")
if "0.3.0 新增" not in s and "## 0.2.0" in s:
    s = s.replace("## 0.2.0", "## 0.3.0")
rd.write_text(s, encoding="utf-8")

# app: E-key verification hook
app = ROOT / "src" / "arica" / "app.py"
s = app.read_text(encoding="utf-8")
s = s.replace('''        if CLI.get("metro_flow"):''', '''        if CLI.get("e_test") and self.frames == 8:
            print("ETEST before prompt=%r nearby=%r mode=%s" % (
                self.prompt, (self.nearby_interior or {}).get("action"), self.mode))
            self._on_press(self.wnd.keys.E)
            print("ETEST after mode=%s kind=%s" % (self.mode, getattr(self.interior, "kind", None)))
        if CLI.get("metro_flow"):''')
app.write_text(s, encoding="utf-8")

# CLI flag
mp = ROOT / "src" / "main.py"
s = mp.read_text(encoding="utf-8")
if '"--e-test"' not in s:
    s = s.replace('    parser.add_argument("--platform-shot", action="store_true")',
                  '    parser.add_argument("--platform-shot", action="store_true")\n'
                  '    parser.add_argument("--e-test", action="store_true")')
    s = s.replace('    app.CLI["platform_shot"] = args.platform_shot',
                  '    app.CLI["platform_shot"] = args.platform_shot\n'
                  '    app.CLI["e_test"] = args.e_test')
    mp.write_text(s, encoding="utf-8")
print("bumped to 0.3.0v")
