import pathlib
p = pathlib.Path("src/arica/interiors.py")
s = p.read_text(encoding="utf-8")
old_start = s.index("    def room(self, w, d, h, floor_col=")
old_end = s.index("class ShopInterior(Interior):")
new = '''    def room(self, w, d, h, floor_col=(0.34, 0.33, 0.31), wall_col=(0.80, 0.78, 0.72),
             accent=None, tile=True, door_x=None, door_w=2.6):
        b = self.builder
        # floor
        b.road_i(0, 0.02, 0, w, d, 0, 1, 1 if tile else 2, 1.0)
        th = 0.24
        b.box_i(0, 0.0, -d * 0.5, w + th, h, th, wall_col)
        b.box_i(-w * 0.5, 0.0, 0, th, h, d, wall_col)
        b.box_i(w * 0.5, 0.0, 0, th, h, d, wall_col)
        if door_x is None:
            b.box_i(0, 0.0, d * 0.5, w + th, h, th, wall_col)
        else:
            left_end = door_x - door_w * 0.5
            right_start = door_x + door_w * 0.5
            lw = left_end - (-w * 0.5)
            if lw > 0.05:
                b.box_i(-w * 0.5 + lw * 0.5, 0.0, d * 0.5, lw, h, th, wall_col)
            rw = w * 0.5 - right_start
            if rw > 0.05:
                b.box_i(right_start + rw * 0.5, 0.0, d * 0.5, rw, h, th, wall_col)
            # header over the door
            b.box_i(door_x, 2.9, d * 0.5, door_w, h - 2.9, th, wall_col)
            # door frame + lit threshold
            b.box_i(door_x, 0.0, d * 0.5 - 0.05, door_w + 0.3, 2.9, 0.06, (0.10, 0.12, 0.16))
            b.box_i(door_x, 2.92, d * 0.5 - 0.32, door_w + 0.5, 0.18, 0.5, (0.95, 0.85, 0.5), emissive=1.0)
            b.glow_i(door_x, 0.04, d * 0.5 - 1.2, 6.0, 3.0, (1.0, 0.92, 0.75), 0.45)
        b.box_i(0, h, 0, w, 0.18, d, (0.86, 0.86, 0.84))
        for i in range(3):
            lx = -w * 0.28 + i * w * 0.28
            b.box_i(lx, h - 0.16, 0, w * 0.16, 0.08, 0.5, (1.0, 0.96, 0.86), emissive=1.6)
            b.glow_i(lx, 0.03, 0, w * 0.55, d * 0.8, (1.0, 0.9, 0.7), 0.3)
        if accent:
            b.box_i(0, 0.0, -d * 0.5 + 0.14, w, 0.22, 0.05, accent)
            b.box_i(0, 0.0, d * 0.5 - 0.14, w, 0.22, 0.05, accent)
        return b


'''
s = s[:old_start] + new + s[old_end:]
# shop uses door gap; remove old front glass/door
s = s.replace('''        self.room(w, d, h, wall_col=(0.82, 0.80, 0.74), accent=tuple(shop.colors))
        b = self.builder
        # storefront glass at front (south, z = +d/2)
        b.box_i(0, 0.0, d * 0.5 - 0.05, w * 0.72, 3.0, 0.08, (0.30, 0.52, 0.62), emissive=0.35)
        # door opening
        b.box_i(-w * 0.28, 0.0, d * 0.5 - 0.06, 2.4, 3.2, 0.1, (0.10, 0.12, 0.16))
        b.box_i(-w * 0.28, 3.2, d * 0.5 - 0.2, 3.0, 0.4, 0.4, (0.95, 0.85, 0.5), emissive=0.8)''','''        self.room(w, d, h, wall_col=(0.82, 0.80, 0.74), accent=tuple(shop.colors), door_x=-w * 0.28)
        b = self.builder
        # storefront glass panels flanking the door
        b.box_i(w * 0.22, 0.0, d * 0.5 - 0.06, w * 0.42, 2.6, 0.06, (0.30, 0.52, 0.62), emissive=0.35)''')
s = s.replace('''        self.spawn = (-w * 0.28, 0.0, d * 0.42)
        self.add_exit(-w * 0.28, d * 0.5 - 0.9, "回到街道")''','''        self.spawn = (-w * 0.28, 0.0, d * 0.34)
        self.add_exit(-w * 0.28, d * 0.5 - 1.2, "回到街道")''')
p.write_text(s, encoding="utf-8")

# interior lighting brighter + spawn facing inward handled in app
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            g.sun_color = st["sun_color"] * 0.16
            g.sky_ambient = np.array([0.30, 0.31, 0.33], F32)
            g.ground_ambient = np.array([0.16, 0.16, 0.17], F32)
            g.fog_color = np.array([0.02, 0.022, 0.03], F32)
            g.fog_density = 0.012
            g.night = 0.35
            self.exposure = 1.15''','''            g.sun_color = st["sun_color"] * 0.22
            g.sky_ambient = np.array([0.62, 0.60, 0.56], F32)
            g.ground_ambient = np.array([0.34, 0.32, 0.30], F32)
            g.fog_color = np.array([0.03, 0.033, 0.042], F32)
            g.fog_density = 0.010
            g.night = 0.3
            self.exposure = 1.05''')
s = s.replace('''        sx, sy, sz = room.spawn
        p.pos = np.array([sx, sy, sz], F32)
        p.cam_yaw = 0.0''','''        sx, sy, sz = room.spawn
        p.pos = np.array([sx, sy, sz], F32)
        inward = getattr(room, "spawn_yaw", None)
        p.cam_yaw = math.pi if inward is None else inward''')
p.write_text(s, encoding="utf-8")
print("ok")
