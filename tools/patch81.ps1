import pathlib

# ---------- city: density-driven street furniture + scatter
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def _street_furniture(self, b, road, x0, x1, z0, z1):
        width = W.W(road.width)
        step = 26.0''','''    def _street_furniture(self, b, road, x0, x1, z0, z1):
        width = W.W(road.width)
        dens = max(0.2, getattr(self.gfx, "density", 1.0))
        step = 26.0 / dens''')
s = s.replace('''                side = 1 if (k % 2 == 0) else -1
                if rng.random() < 0.35:
                    continue''','''                side = 1 if (k % 2 == 0) else -1
                if rng.random() < (1.0 - min(1.0, dens) * 0.55):
                    continue''')
s = s.replace('''                if rng.random() < 0.5:
                    add_tree(b, px + 6.0, pz, rng.uniform(0.8, 1.15))
                if rng.random() < 0.45:
                    self._parked_car(b, px + 12.0, pz, 0.0 if side > 0 else math.pi)''','''                if rng.random() < 0.5 * dens:
                    add_tree(b, px + 6.0, pz, rng.uniform(0.8, 1.15))
                if rng.random() < 0.45 * dens:
                    self._parked_car(b, px + 12.0, pz, 0.0 if side > 0 else math.pi)''')
s = s.replace('''                side = 1 if (k % 2 == 1) else -1
                if rng.random() < 0.35:
                    continue''','''                side = 1 if (k % 2 == 1) else -1
                if rng.random() < (1.0 - min(1.0, dens) * 0.55):
                    continue''')
s = s.replace('''                if rng.random() < 0.5:
                    add_tree(b, px, pz + 6.0, rng.uniform(0.8, 1.15))
                if rng.random() < 0.45:
                    self._parked_car(b, px, pz + 12.0, math.pi * 0.5 if side > 0 else -math.pi * 0.5)''','''                if rng.random() < 0.5 * dens:
                    add_tree(b, px, pz + 6.0, rng.uniform(0.8, 1.15))
                if rng.random() < 0.45 * dens:
                    self._parked_car(b, px, pz + 12.0, math.pi * 0.5 if side > 0 else -math.pi * 0.5)''')
s = s.replace('''        # in empty outer blocks add a few trees and hedges
        if abs(x0) > 2400 or abs(z0) > 2400:
            for _ in range(6):''','''        # in empty outer blocks add a few trees and hedges
        dens = max(0.2, getattr(self.gfx, "density", 1.0))
        if (abs(x0) > 2400 or abs(z0) > 2400) and dens > 0.5:
            for _ in range(int(6 * dens)):''')
p.write_text(s, encoding="utf-8")

# ---------- NPC count from preset
p = pathlib.Path("src/arica/actors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def update(self, dt, player, colliders, radius, city, clock=None):''','''    def update(self, dt, player, colliders, radius, city, clock=None, target=None):''')
s = s.replace('''        # spawn
        target = 8 if radius < 60 else (22 if radius < 150 else 46)''','''        # spawn
        if target is None:
            target = 8 if radius < 60 else (22 if radius < 150 else 46)''')
p.write_text(s, encoding="utf-8")

# ---------- app wiring
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    def apply_preset(self, name):
        q = config.QUALITY[name]
        self.preset = name
        g = self.gfx
        g.quality = name
        g.set_render_scale(q["render_scale"])
        g.fog_density = q["fog_density"]
        g.bloom = q["bloom"]
        g.has_shadow = q["shadows"] and self.shadows_owned()
        g.rt = q["shadows"] and self.rt_owned() and name != "low"
        if g.rt:
            g.ensure_reflection()
        self.detail_radius = q["detail_radius"]
        self.view_radius = q["radius"]
        self.fps_cap = q["fps_cap"]
        self.npc_radius = q["npc_radius"]''','''    def apply_preset(self, name):
        q = config.QUALITY[name]
        old_density = getattr(self.gfx, "density", None)
        self.preset = name
        g = self.gfx
        g.quality = name
        g.set_render_scale(q["render_scale"])
        g.fog_density = q["fog_density"]
        g.bloom = q["bloom"]
        g.lod = q["lod"]
        g.density = q["density"]
        g.set_shadow_size(q["shadow_size"])
        g.has_shadow = q["shadows"] and self.shadows_owned()
        g.rt = q.get("reflections", True) and self.rt_owned() and name != "low"
        if g.rt:
            g.ensure_reflection()
        self.detail_radius = q["detail_radius"]
        self.view_radius = q["radius"]
        self.fps_cap = q["fps_cap"]
        self.npc_radius = q["npc_radius"]
        self.npc_count = q["npc_count"]
        # street furniture density is baked into chunks: rebuild them on change
        if old_density is not None and abs(old_density - q["density"]) > 1e-3 and getattr(self, "chunks", None):
            for chunk in self.chunks.values():
                self.city.release_chunk(chunk)
            self.chunks.clear()''')
s = s.replace('''            self.npcs.update(dt, p, colliders, self.npc_radius, self.city, self.clock)''','''            self.npcs.update(dt, p, colliders, self.npc_radius, self.city, self.clock,
                             target=getattr(self, "npc_count", None))''')
p.write_text(s, encoding="utf-8")
print("ok")
