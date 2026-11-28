import pathlib
p = pathlib.Path("README.md")
s = p.read_text(encoding="utf-8")
s = s.replace('''- 帧率目标取决于显卡：在 Intel Arc Pro 集显上实测中配约 60–180 FPS、顶配约 50–90 FPS。
  三档的渲染半径、分辨率、帧率上限按设计生效，但"顶配 750–2700 FPS"需要更强硬件或进一步降载。''','''- 帧率取决于显卡：在 Intel Arc Pro 集显上实测——低配锁 30 FPS（实际几乎不耗 GPU），
  中配约 85–180 FPS，顶配（1.3× 超采样 + 2048 阴影 + 反射 + 64 个行人）约 35–50 FPS。
  顶配优先画质；如果更想要“顶配 750+ FPS”，需要关掉超采样/阴影或换独显，那就不是“顶级”了。''')
p.write_text(s, encoding="utf-8")
print("ok")
