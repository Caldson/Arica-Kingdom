import pathlib
# ---- app: far skyline, clock to npcs, bike hours
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''            if not CLI["no_city"]:
                self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)''','''            if not CLI["no_city"]:
                self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)
                if self.preset == "high":
                    self.city.draw_far(g, self.camera)''')
s = s.replace('''            self.npcs.update(dt, p, colliders, self.npc_radius, self.city)''','''            self.npcs.update(dt, p, colliders, self.npc_radius, self.city, self.clock)''')
s = s.replace('''        elif kind == "bike":
            self._toggle_bike(poi)''','''        elif kind == "bike":
            if not self.bike and not self.clock.is_open(poi.data.get("open", "0:00"), poi.data.get("close", "23:59")):
                self.toast = f"{poi.name} 已结束营业（{poi.data.get('open')}—{poi.data.get('close')}）"
                self.toast_timer = 2.5
                return
            self._toggle_bike(poi)''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/config.py")
s = p.read_text(encoding="utf-8")
s = s.replace('"detail_radius": 300.0,', '"detail_radius": 440.0,')
p.write_text(s, encoding="utf-8")

# ---- NPCManager with student schedules
p = pathlib.Path("src/arica/actors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''class NPCManager:
    def __init__(self, gfx):
        self.gfx = gfx
        self.chars = CharacterRenderer(gfx)
        self.peds = []
        self.traffic = []

    def update(self, dt, player, colliders, radius, city):''','''UNIFORMS = [
    (0.96, 0.96, 0.98), (0.20, 0.30, 0.52), (0.85, 0.25, 0.32), (0.30, 0.55, 0.45),
]


class StudentState:
    __slots__ = ("pos", "target", "phase", "shirt", "skin", "pants", "hair", "yaw", "speed", "done")

    def __init__(self, x, z, tx, tz, shirt):
        self.pos = np.array([x, 0.0, z], F32)
        self.target = np.array([tx, 0.0, tz], F32)
        self.phase = random.uniform(0, 6)
        self.shirt = shirt
        self.skin = random.choice(SKIN)
        self.pants = (0.16, 0.18, 0.26) if random.random() < 0.6 else (0.30, 0.30, 0.32)
        self.hair = random.choice(HAIR)
        self.yaw = math.atan2(tx - x, tz - z)
        self.speed = random.uniform(1.2, 1.7)
        self.done = False

    def update(self, dt):
        dx = self.target[0] - self.pos[0]
        dz = self.target[2] - self.pos[2]
        d = math.hypot(dx, dz)
        if d < 2.0:
            self.done = True
            return
        self.yaw = math.atan2(dx, dz)
        self.phase += dt * 6.5
        self.pos[0] += dx / d * self.speed * dt
        self.pos[2] += dz / d * self.speed * dt


class NPCManager:
    def __init__(self, gfx):
        self.gfx = gfx
        self.chars = CharacterRenderer(gfx)
        self.peds = []
        self.traffic = []
        self.students = []
        self._student_spawn_cd = 0.0

    def _school_window(self, clock, name, kind):
        m = clock.minutes_now()
        if kind == "university":
            return (360 <= m <= 380) or (1080 <= m <= 1100)
        # primary school
        if 445 <= m <= 499 or 975 <= m <= 1005 or 1035 <= m <= 1050 or 1095 <= m <= 1110:
            return True
        return False

    def update(self, dt, player, colliders, radius, city, clock=None):''')
s = s.replace('''        keep = []
        for p in self.peds:
            d = math.hypot(p.pos[0] - player.pos[0], p.pos[2] - player.pos[2])
            if d < radius + 30:
                p.update(dt, colliders)
                keep.append(p)
        self.peds = keep''','''        keep = []
        for p in self.peds:
            d = math.hypot(p.pos[0] - player.pos[0], p.pos[2] - player.pos[2])
            if d < radius + 30:
                p.update(dt, colliders)
                keep.append(p)
        self.peds = keep
        self._update_students(dt, player, clock)

    def _update_students(self, dt, player, clock):
        if clock is None:
            return
        self._student_spawn_cd -= dt
        # find nearby schools / university with active schedule
        active = []
        for poi in W.POIS:
            if poi.kind not in ("university", "school"):
                continue
            d = math.hypot(W.W(poi.x) - player.pos[0], W.W(poi.z) - player.pos[2])
            if d > 160:
                continue
            if self._school_window(clock, poi.name, poi.kind):
                active.append((poi, d))
        if active and self._student_spawn_cd <= 0 and len(self.students) < 24:
            self._student_spawn_cd = 1.2
            poi, d = active[0]
            gx = W.W(poi.x) + random.uniform(-W.W(poi.w) * 0.45, W.W(poi.w) * 0.45)
            gz = W.W(poi.z) + W.W(poi.d) * 0.52
            tx = W.W(poi.x) + random.uniform(-6, 6)
            tz = W.W(poi.z) + random.uniform(-6, 6)
            self.students.append(StudentState(gx, gz, tx, tz, random.choice(UNIFORMS)))
        keep = []
        for st in self.students:
            d = math.hypot(st.pos[0] - player.pos[0], st.pos[2] - player.pos[2])
            if d > 190 or st.done:
                continue
            st.update(dt)
            keep.append(st)
        self.students = keep''')
s = s.replace('''        c = self.chars
        c.begin()
        for p in self.peds:
            c.add_character(p.pos[0], 0.0, p.pos[2], p.yaw, p.phase, True,
                            p.skin, p.shirt, p.pants, p.hair)
        c.draw(cam)''','''        c = self.chars
        c.begin()
        for p in self.peds:
            c.add_character(p.pos[0], 0.0, p.pos[2], p.yaw, p.phase, True,
                            p.skin, p.shirt, p.pants, p.hair)
        for st in self.students:
            c.add_character(st.pos[0], 0.0, st.pos[2], st.yaw, st.phase, True,
                            st.skin, st.shirt, st.pants, st.hair)
        c.draw(cam)''')
p.write_text(s, encoding="utf-8")
print("ok")
