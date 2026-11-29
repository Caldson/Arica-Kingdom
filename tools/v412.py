import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
s=s.replace('''            user = self.account or simpledialog.askstring("VTX 账户", "请输入 VTX 登录名：", parent=root)
            pw = simpledialog.askstring("VTX 账户", "请输入密码：", show="•", parent=root) if user else None''','''            user = simpledialog.askstring("VTX 账户", "请输入 VTX 登录名：", parent=root,
                                          initialvalue=self.account or "")
            pw = simpledialog.askstring("VTX 账户", "请输入密码：", show="•", parent=root) if user else None''')
p.write_text(s,encoding="utf-8")

import json
root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "4.1.1v"','GAME_VERSION = "4.1.2v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("4.1.1.0","4.1.2.0").replace("4.1.1v","4.1.2v").replace("4, 1, 1, 0","4, 1, 2, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("4.1.1v","4.1.2v").replace("4.1.1","4.1.2"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="4.1.2v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("4.1.2 patched")
