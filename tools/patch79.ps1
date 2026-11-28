import pathlib, re

# ---------------- config: three very different presets
p = pathlib.Path("src/arica/config.py")
s = p.read_text(encoding="utf-8")
start = s.index("QUALITY = {")
end = s.index("DLC = {")
new = '''QUALITY = {
    # LOW: everything that can be turned off is off. 50 m bubble, half resolution,
    # no shadows / bloom / light pools / reflections, sparse street furniture.
    "low": {
        "label": "低配",
        "radius": 50.0,
        "detail_radius": 50.0,
        "render_scale": 0.5,
        "bloom": False,
        "glow": False,
        "shadows": False,
        "reflections": False,
        "fog_density": 0.030,
        "npc_radius": 50.0,
        "npc_count": 5,
        "fps_cap": 30,
        "fov": 70.0,
        "density": 0.35,
        "lod": 0,
        "shadow_size": 512,
    },
    # MEDIUM: balanced - keeps the city readable while shaving the expensive bits.
    "medium": {
        "label": "中配",
        "radius": 100.0,
        "detail_radius": 140.0,
        "render_scale": 0.9,
        "bloom": True,
        "glow": True,
        "shadows": True,
        "reflections": True,
        "fog_density": 0.0062,
        "npc_radius": 100.0,
        "npc_count": 22,
        "fps_cap": 300,
        "fov": 66.0,
        "density": 0.8,
        "lod": 1,
        "shadow_size": 1024,
    },
    # HIGH: top tier - supersampled, 2 km draw, full detail, dense street life.
    "high": {
        "label": "顶配",
        "radius": 2000.0,
        "detail_radius": 480.0,
        "render_scale": 1.3,
        "bloom": True,
        "glow": True,
        "shadows": True,
        "reflections": True,
        "fog_density": 0.0011,
        "npc_radius": 220.0,
        "npc_count": 64,
        "fps_cap": 0,
        "fov": 64.0,
        "density": 1.35,
        "lod": 2,
        "shadow_size": 2048,
    },
}

'''
s = s[:start] + new + s[end:]
p.write_text(s, encoding="utf-8")

# ---------------- gfx: lod/density + shadow size + u_lod
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''uniform sampler2D u_reflection;
uniform vec2 u_screen;
uniform float u_wet;''','''uniform sampler2D u_reflection;
uniform vec2 u_screen;
uniform float u_wet;
uniform float u_lod;''')
s = s.replace('''        self.bloom = True
        self.time = 0.0
        self.shadow_size = 2048''','''        self.bloom = True
        self.time = 0.0
        self.lod = 1.0
        self.density = 1.0
        self.shadow_size = 2048''')
s = s.replace('''            "u_screen": (float(self.scene_size[0]), float(self.scene_size[1])), "u_wet": self.wet,''','''            "u_screen": (float(self.scene_size[0]), float(self.scene_size[1])), "u_wet": self.wet,
            "u_lod": float(self.lod),''')
s = s.replace('''    def set_render_scale(self, scale):''','''    def set_shadow_size(self, size):
        size = int(size)
        if size == self.shadow_size:
            return
        self.shadow_size = size
        try:
            self.shadow_tex.release()
            self.shadow_fbo.release()
        except Exception:
            pass
        self._setup_shadow()

    def set_render_scale(self, scale):''')
p.write_text(s, encoding="utf-8")
print("ok")
