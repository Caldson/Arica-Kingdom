import pathlib
p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace("- 游戏内购买会写入权益，并同步到 VTX 账号的游戏数据（换机登录可恢复）。",
              "- 游戏内购买会写入权益，并同步到 VTX 账号的游戏数据（换机登录可恢复）。\n- **商店购买同步**：登录游戏或按 F4 打开 DLC 商店时，会读取 VTX 账号的商店购买库（/api/me 的 library），网页商店买的 DLC 会自动解锁；走到未解锁线路入口时也会触发一次同步。")
p.write_text(s, encoding="utf-8")
print("readme note")
