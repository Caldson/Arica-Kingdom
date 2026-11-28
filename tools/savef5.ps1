import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        if key == K.P and self.playing and self.state == "play":
            self.state = "worldmap"
            return''','''        if key == K.F5:
            if self.playing and self.account:
                self._write_save()
            return
        if key == K.P and self.playing and self.state == "play":
            self.state = "worldmap"
            return''')
p.write_text(s, encoding="utf-8")
p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace('''- **登录与存档**：''','''- **自动存档**：进入游戏后每 60 秒自动保存；按 Esc 打开暂停菜单、按 F5、关闭窗口、暂停菜单退出时都会保存；
  写盘采用临时文件 + 原子替换并保留 `.bak` 备份，存档损坏时自动回退/抢救，不会再因为写入中断而整份丢失。
  在商店/地铁等室内保存时记录的是进门前的街道坐标，不会把室内坐标当成街道坐标。
- **登录与存档**：''')
p.write_text(s, encoding="utf-8")
print("ok")
