import pathlib, json
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
old='''        import webbrowser
        vtx = usd * 0.05
        if not user or not pw or not self.vtx_token:
            self.toast = "需要先登录 VTX 账户才能充值"
            self.toast_timer = 2.6
            return
        url = f"https://xsmmc.caldson.us.ci/API_VTXPAY.html?amount={usd}&user={user}"
        self._topup_pending = {"usd": usd, "vtx": vtx, "before": self.vtx_balance,
                               "at": time.time()}
        self._topup_checked = time.time() + 1.0
        try:
            webbrowser.open(url)
            self.toast = f"已打开充值页：${usd} → {vtx:.2f} VTX · 支付后自动到账"
        except Exception as exc:
            self.toast = f"无法打开充值页：{exc}"
        self.toast_timer = 3.5
        self._refresh_balance()'''
new='''        vtx = usd * 0.05
        if not user or not pw or not self.vtx_token:
            self.toast = "需要先登录 VTX 账户才能充值"
            self.toast_timer = 2.6
            return
        try:
            from . import vtx_sdk
            api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
            api.set_token(self.vtx_token)
            api.pay(f"{vtx:.2f}", "XRing", f"Arica Kingdom 充值 ${usd:.2f} 游戏币",
                    name=user[:20], password=pw)
            self.player.money = float(self.player.money) + usd
            self.money = self.player.money
            self._write_save(silent=True)
            self.toast = f"充值成功：游戏币 +${usd:.2f}（消耗 {vtx:.2f} VTX）"
        except Exception as exc:
            self.toast = f"充值失败：{exc}"
        self.toast_timer = 4.0
        self._refresh_balance()'''
if old not in s: raise SystemExit("pattern missing")
s=s.replace(old,new)
p.write_text(s,encoding="utf-8")

root = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub"); xr = root/"Vitual XRing"
cfg = pathlib.Path("src/arica/config.py"); s = cfg.read_text(encoding="utf-8").replace('GAME_VERSION = "4.1.4v"','GAME_VERSION = "4.1.5v"'); cfg.write_text(s, encoding="utf-8")
vi = pathlib.Path("build/version_info.txt"); s = vi.read_text(encoding="utf-8", errors="replace").replace("4.1.4.0","4.1.5.0").replace("4.1.4v","4.1.5v").replace("4, 1, 4, 0","4, 1, 5, 0"); vi.write_text(s, encoding="utf-8")
rd = pathlib.Path("README.md"); s = rd.read_text(encoding="utf-8").replace("4.1.4v","4.1.5v").replace("4.1.4","4.1.5"); rd.write_text(s, encoding="utf-8")
sh = xr/"shop.json"; d = json.loads(sh.read_text(encoding="utf-8"))
for it in d.get("游戏", []):
    if it["id"]=="arica-kingdom": it["gameVersion"]="4.1.5v"
sh.write_text(json.dumps(d, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("4.1.5 patched")
