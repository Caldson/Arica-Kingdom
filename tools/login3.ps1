import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        self.login["busy"] = True
        self.login["error"] = ""
        self.login["_result"] = None''','''        self.login["busy"] = True
        self.login["error"] = ""
        self.login["_result"] = None
        print("LOGIN try", user)''')
s = s.replace('''            self.state = "title"
            self.playing = False
            self.screens.open(ui.title_screen(self))
            self.toast = f"已登录 {self.account_name} · 存档已绑定账号"''','''            print("LOGIN ok", self.account_name)
            self.state = "title"
            self.playing = False
            self.screens.open(ui.title_screen(self))
            self.toast = f"已登录 {self.account_name} · 存档已绑定账号"''')
s = s.replace('''        else:
            self.login["error"] = res[1] or "登录失败"''','''        else:
            self.login["error"] = res[1] or "登录失败"
            print("LOGIN err", self.login["error"])''')
p.write_text(s, encoding="utf-8")
print("ok")
