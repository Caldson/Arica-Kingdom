import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            self.camera.width, self.camera.height = fw, fh
            # make sure the default framebuffer viewport matches right away
            self.ctx.viewport = (0, 0, fw, fh)''','''            self.camera.width, self.camera.height = fw, fh
            # make sure the default framebuffer viewport matches right away
            self.ctx.viewport = (0, 0, fw, fh)
            print(f"VIEWPORT {fw}x{fh} (internal {self.gfx.width}x{self.gfx.height})")''')
p.write_text(s, encoding="utf-8")
print("ok")
