import pathlib
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")

s = s.replace('''from . import config
from . import interiors''','''from . import config
from . import interiors
from .inventory import Inventory
from .loot import BottleField''')

s = s.replace('''        self.npcs = NPCManager(self.gfx)''','''        self.npcs = NPCManager(self.gfx)
        self.inventory = Inventory()
        self.bottles = BottleField(self.gfx)
        self.near_bottle = None
        self.minimap = True''')

# keys: P toggle, 1-9 hotbar
s = s.replace('''        elif key == K.F1:
            self.help = not self.help''','''        elif key == K.P:
            self.minimap = not self.minimap
            self.toast = "小地图：开" if self.minimap else "小地图：关"
            self.toast_timer = 1.4
        elif key in (K.NUMBER_1, K.NUMBER_2, K.NUMBER_3, K.NUMBER_4, K.NUMBER_5,
                     K.NUMBER_6, K.NUMBER_7, K.NUMBER_8, K.NUMBER_9):
            self._use_hotbar(self._number_index(key))
        elif key == K.F1:
            self.help = not self.help''')
s = s.replace('''    def _set_mouse(self, exclusive):''','''    @staticmethod
    def _number_index(key):
        K = getattr(GameApp, "_keys", None)
        return 0

    def _use_hotbar(self, index):
        p = self.player
        msg = self.inventory.use(index, p)
        self.inventory.selected = index
        self.money = p.money
        self.hp = p.hp
        self.hunger = p.hunger
        self.toast = msg
        self.toast_timer = 2.2

    def _pick_bottle(self, b):
        uid, x, z = b
        n = self.inventory.add("空瓶子", "bottle", 0.0, 1)
        if n == 0:
            self.toast = "物品栏已满 · 先去废品回收站卖掉一些"
            self.toast_timer = 2.4
            return
        self.bottles.take(uid)
        self.toast = f"拾取 空瓶子 ×{n}（回收站 $1.00/个）"
        self.toast_timer = 2.2

    def _set_mouse(self, exclusive):''')

# number index helper replaced properly after class definition: simpler mapping in _on_press
s = s.replace('''        elif key in (K.NUMBER_1, K.NUMBER_2, K.NUMBER_3, K.NUMBER_4, K.NUMBER_5,
                     K.NUMBER_6, K.NUMBER_7, K.NUMBER_8, K.NUMBER_9):
            self._use_hotbar(self._number_index(key))''','''        elif key in self._NUMBER_KEYS:
            self._use_hotbar(self._NUMBER_KEYS[key])''')
s = s.replace('''    @staticmethod
    def _number_index(key):
        K = getattr(GameApp, "_keys", None)
        return 0

''','''''')
s = s.replace('''    # ------------------------------------------------------------------ setup
    def _setup_camera_from_cli(self):''','''    _NUMBER_KEYS = {}

    # ------------------------------------------------------------------ setup
    def _setup_camera_from_cli(self):''')
# build the key map inside __init__ after super()
s = s.replace('''        super().__init__(**kwargs)
        self.gfx = Gfx(self.ctx, self.wnd.width, self.wnd.height)''','''        super().__init__(**kwargs)
        K = self.wnd.keys
        GameApp._NUMBER_KEYS = {getattr(K, f"NUMBER_{i}"): i - 1 for i in range(1, 10)}
        self.gfx = Gfx(self.ctx, self.wnd.width, self.wnd.height)''')

# update bottles each frame
s = s.replace('''        if self.mode == "city":
            self.npcs.update(dt, p, colliders, self.npc_radius, self.city, self.clock,
                             target=getattr(self, "npc_count", None))''','''        if self.mode == "city":
            self.npcs.update(dt, p, colliders, self.npc_radius, self.city, self.clock,
                             target=getattr(self, "npc_count", None))
            self.bottles.update(p.pos, list(self.chunks.keys()), radius=70.0)''')

# draw bottles
s = s.replace('''            if not CLI["no_city"]:
                self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)
                if self.preset == "high":
                    self.city.draw_far(g, self.camera)''','''            if not CLI["no_city"]:
                self.city.draw(g, self.camera, self.visible_chunks, self.visible_landmarks)
                self.bottles.draw(self.camera, self.player.pos, g.night)
                if self.preset == "high":
                    self.city.draw_far(g, self.camera)''')

# interaction: bottles take priority, recycle station added
s = s.replace('''        self.nearby = best
        if best is None:
            self.prompt = ""
            return''','''        bottle = self.bottles.nearest(p.pos) if self.mode == "city" else None
        if bottle is not None:
            bd = math.hypot(bottle[1] - p.pos[0], bottle[2] - p.pos[2])
            if best is None or bd < best_d - 0.3:
                self.near_bottle = bottle
                self.nearby = None
                self.prompt = f"[E] 拾取 空瓶子（{self.inventory.bottle_count()}）"
                return
        self.near_bottle = None
        self.nearby = best
        if best is None:
            self.prompt = ""
            return''')
s = s.replace('''            "school": f"[E] {best.name}",
        }''','''            "school": f"[E] {best.name}",
            "recycle": f"[E] {best.name} · 出售空瓶子",
        }''')
s = s.replace('''        poi = self.nearby
        if poi is None:
            return
        kind = poi.kind''','''        if self.near_bottle is not None and not self.screens.is_open():
            self._pick_bottle(self.near_bottle)
            self.near_bottle = None
            return
        poi = self.nearby
        if poi is None:
            return
        kind = poi.kind''')
s = s.replace('''        elif kind == "bike":''','''        elif kind == "recycle":
            self.screens.open(ui.recycle_screen(self))
            self.state = "recycle"
        elif kind == "bike":''')

# save / load inventory
s = s.replace('''            "pos": [round(self.player.pos[0] / W.S, 2), round(self.player.pos[2] / W.S, 2)],
        }''','''            "pos": [round(self.player.pos[0] / W.S, 2), round(self.player.pos[2] / W.S, 2)],
            "inv": self.inventory.to_save(),
            "bottles": sorted(self.bottles.taken)[:4000],
            "minimap": self.minimap,
        }''')
s = s.replace('''            pos = data.get("pos")
            if pos:
                self.player.pos = np.array([W.W(pos[0]), 0.0, W.W(pos[1])], F32)
            self.state = "title"''','''            pos = data.get("pos")
            if pos:
                self.player.pos = np.array([W.W(pos[0]), 0.0, W.W(pos[1])], F32)
            self.inventory.from_save(data.get("inv", []))
            self.bottles.taken.update(data.get("bottles", []))
            self.minimap = bool(data.get("minimap", True))
            self.state = "title"''')
p.write_text(s, encoding="utf-8")
print("ok")
