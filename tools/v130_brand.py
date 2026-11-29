import pathlib, json
# branding in version resource
vi = pathlib.Path("build/version_info.txt")
s = vi.read_text(encoding="utf-8", errors="replace")
s = s.replace("Arica Studio / Vitual XRing", "XRing Studios").replace("Copyright (C) 2026 Arica Studio", "Copyright (C) 2026 XRing Studios")
vi.write_text(s, encoding="utf-8")
# copy metro asset pack
src_dir = pathlib.Path("photo_src/AricaKingdomTransportation")
dst = pathlib.Path("assets/transportation")
dst.mkdir(parents=True, exist_ok=True)
for f in src_dir.glob("*.png"):
    (dst / f.name).write_bytes(f.read_bytes())
# README branding + assets note
rd = pathlib.Path("README.md")
s = rd.read_text(encoding="utf-8").replace("0.3.4", "1.3.0").replace("1.2.0v", "1.3.0v").replace("1.2.0", "1.3.0")
s = s.replace("Arica Studio / XRing", "XRing Studios").replace("Arica Studio", "XRing Studios")
if "XRing Studios" not in s:
    s += "\n\n---\n\n© 2026 XRing Studios\n"
s = s.replace("## 操作", "## 1.3.0\n\n- 每个小区都有自己的物业购房入口；\n- 地铁素材（XRing Studios Transportation）收入 `assets/transportation/`；\n- 修复商店同捆包识别、游戏内 VTX 支付 name 校验、充值密码流程。\n\n## 操作", 1)
rd.write_text(s, encoding="utf-8")
print("branding/assets done")
