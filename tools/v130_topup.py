import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _open_topup(self, usd):
        import webbrowser''','''    def _open_topup(self, usd):
        # direct in-game password login (no cross-language messaging)
        try:
            import tkinter as tk
            from tkinter import simpledialog
            root = tk.Tk()
            root.withdraw()
            user = self.account or simpledialog.askstring("VTX 账户", "请输入 VTX 登录名：", parent=root)
            pw = simpledialog.askstring("VTX 账户", "请输入密码：", show="•", parent=root) if user else None
            root.destroy()
            if user and pw:
                from . import vtx_sdk
                api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
                data = api.login(user, pw)
                self.vtx_token = data.get("token", "") or ""
                self.account = user
                self.account_name = (data.get("account") or {}).get("username") or user
                self._refresh_balance()
        except Exception as exc:
            print("topup login skipped", exc)
        import webbrowser''')
p.write_text(s, encoding="utf-8")
print("topup password flow added")
