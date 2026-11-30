import json, sys, pathlib
sys.path.insert(0, "src")
from arica import vtx_sdk

login = "Kitawaga"
pw = "100%Security"
src = pathlib.Path.home() / "AppData/Roaming/AricaKingdom/save_Kitawaga.json"
local = json.loads(src.read_text(encoding="utf-8"))
payload = {
    "version": local.get("version", ""),
    "saved_at": local.get("saved_at", ""),
    "money": float(local.get("money", 0)),
    "hp": float(local.get("hp", 100)),
    "hunger": float(local.get("hunger", 100)),
    "house": bool(local.get("house", False)),
    "house_name": str(local.get("house_name", "") or ""),
    "vehicle": local.get("vehicle"),
    "battery": float(local.get("battery", 100)),
    "dlc": list(local.get("dlc") or []),
    "pos": list(local.get("pos") or [0, 0]),
    "yaw": float(local.get("yaw", 0)),
    "inv": local.get("inv") or [],
    "ticket": bool(local.get("ticket", False)),
    "resort_ticket": bool(local.get("resort_ticket", False)),
    "resort_hotel_days": int(local.get("resort_hotel_days", 0)),
}
api = vtx_sdk.VTX("https://xsmmc.caldson.us.ci")
session = api.login(login, pw)
print("LOGIN", session.get("login"), "money", (session.get("account") or {}).get("money"))
api.set_token(session.get("token", ""))
try:
    cur = api.get_data("arica-kingdom")
    gd = cur.get("gameData") or {}
    old = gd.get("save") or {}
    print("CLOUD_BEFORE", old.get("saved_at"), "money", old.get("money"))
    if str(old.get("saved_at", "")) > str(payload["saved_at"]):
        print("ABORT cloud newer")
        raise SystemExit(0)
except SystemExit:
    raise
except Exception as exc:
    print("no existing cloud data", exc)
res = api.set_data("arica-kingdom", {"save": payload, "dlc": payload["dlc"]})
print("PUT", res.get("ok"), "keys", res.get("keys"))
back = api.get_data("arica-kingdom")
saved = (back.get("gameData") or {}).get("save") or {}
print("VERIFY", saved.get("saved_at"), saved.get("money"), saved.get("pos"), "dlc", len(saved.get("dlc") or []))
