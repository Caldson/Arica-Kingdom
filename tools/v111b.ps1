import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if self._balance_result is not None:
            self.vtx_balance = self._balance_result
            self._balance_result = None
            pend = self._topup_pending
            if pend is not None:
                before = pend["before"] if pend["before"] is not None else 0.0
                if self.vtx_balance >= before + pend["vtx"] * 0.98:''','''        if self._balance_result is not None:
            self.vtx_balance = self._balance_result
            self._balance_result = None
            if self.state == "topup":
                self.screens.open(ui.topup_screen(self))
            pend = self._topup_pending
            if pend is not None and pend["before"] is None:
                pend["before"] = self.vtx_balance
                pend = None
            if pend is not None:
                before = pend["before"]
                if self.vtx_balance >= before + pend["vtx"] * 0.98:''')
p.write_text(s, encoding="utf-8")
print("ok")
