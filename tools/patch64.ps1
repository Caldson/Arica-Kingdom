import pathlib
# ---- denser blocks
p = pathlib.Path("src/arica/city.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        nx = max(1, min(4, int(round(block.w / 16.0))))
        nz = max(1, min(4, int(round(block.d / 16.0))))''','''        nx = max(1, min(6, int(round(block.w / 12.0))))
        nz = max(1, min(6, int(round(block.d / 12.0))))''')
s = s.replace('''                if rng.random() < 0.07:
                    continue''','''                if rng.random() < 0.05:
                    continue''')
s = s.replace('''                gap = 0.8''','''                gap = 0.4''')

# ---- far skyline construction + draw
s = s.replace('''    def __init__(self, gfx):
        self.gfx = gfx
        self.chunks = {}
        self.landmarks = []
        self.buildings = BUILDING_BUCKETS
        self._build_landmarks()''','''    def __init__(self, gfx):
        self.gfx = gfx
        self.chunks = {}
        self.landmarks = []
        self.buildings = BUILDING_BUCKETS
        self._build_landmarks()
        self.far_vao = None
        self.far_arrays = self._build_far_skyline()''')
s = s.replace('''    def _ensure_landmark(self, lm):''','''    def _build_far_skyline(self):
        """Cheap silhouette blocks for the 0.4–2 km ring (顶配 draw distance)."""
        b = Builder()
        rng = random.Random(4242)
        for blk in W.BLOCKS:
            cx, cz = W.W(blk.cx), W.W(blk.cz)
            dist = math.hypot(cx, cz)
            if dist < 420.0 or dist > 2300.0:
                continue
            district = W.district_at(blk.cx, blk.cz)
            h = rng.uniform(18, 46) if district in ("downtown", "midtown") else rng.uniform(8, 20)
            b.building(cx, cz, W.W(blk.w) * 0.72, h, W.W(blk.d) * 0.72,
                       0.0, rng.choice(W.PALETTE), 0.5, seed=rng.random() * 50)
            # a second smaller mass for variety
            b.building(cx + rng.uniform(-8, 8), cz + rng.uniform(-8, 8),
                       W.W(blk.w) * 0.3, h * rng.uniform(0.5, 0.8), W.W(blk.d) * 0.3,
                       0.0, rng.choice(W.PALETTE), 0.45, seed=rng.random() * 50)
        # procedural fringe outside the road grid, out to 2.4 km
        for gx in range(-9, 10):
            for gz in range(-9, 10):
                x, z = gx * 260.0, gz * 260.0
                if abs(x) < 700 and abs(z) < 700:
                    continue
                if math.hypot(x, z) > 2350:
                    continue
                if abs(x) < 1000 and abs(z) < 1050:
                    continue  # real grid already covers this area
                for _ in range(3):
                    h = rng.uniform(6, 30)
                    b.building(x + rng.uniform(-90, 90), z + rng.uniform(-90, 90),
                               rng.uniform(24, 70), h, rng.uniform(24, 70),
                               0.0, rng.choice(W.PALETTE), 0.4, seed=rng.random() * 50)
        return b.arrays()

    def ensure_far(self):
        if self.far_vao is None:
            arrays = self.far_arrays
            self.far_vao = {}
            for key, data in arrays.items():
                if len(data) == 0:
                    continue
                prog, geom, fmt, attrs, gf, ga = self._type_spec(key)
                vao, ibo, n = self.gfx.make_vao(prog, geom, data.tobytes(), len(data), fmt, attrs, gf, ga)
                self.far_vao[key] = (vao, ibo, n, geom)
        return self.far_vao

    def _ensure_landmark(self, lm):''')
s = s.replace('''    def draw(self, gfx, cam, chunks, landmarks):''','''    def draw_far(self, gfx, cam):
        vaos = self.ensure_far()
        for key in ("city",):
            entry = vaos.get(key)
            if entry is None:
                continue
            prog = gfx.programs["city"]
            gfx._common(prog, cam)
            gfx.draw_inst(entry[0], entry[3], entry[2])

    def draw(self, gfx, cam, chunks, landmarks):''')
p.write_text(s, encoding="utf-8")
print("ok")
