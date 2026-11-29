import pathlib
p = pathlib.Path("src/arica/app.py"); s = p.read_text(encoding="utf-8")
s = s.replace('''    def _open_topup(self, usd):
        # direct in-game password login (no cross-language messaging)
        try:''','''    def _open_topup(self, usd):
        # direct in-game password login (no cross-language messaging)
        user = None
        pw = None
        try:''')
s = s.replace('''        self._topup_pending = {"usd": usd, "vtx": vtx, "before": self.vtx_balance,
                               "at": time.time()}
        self._topup_checked = time.time() + 1.0
        try:''','''        if not user or not pw:
            self.toast = "需要 VTX 登录密码才能充值"
            self.toast_timer = 2.4
            return
        self._topup_pending = {"usd": usd, "vtx": vtx, "before": self.vtx_balance,
                               "at": time.time()}
        self._topup_checked = time.time() + 1.0
        try:''')
p.write_text(s, encoding="utf-8")
print("topup pw guard")
