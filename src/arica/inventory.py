"""0.2.0: 9-slot hotbar inventory."""
from __future__ import annotations

from . import config

KIND_COLORS = {
    "bottle": (0.95, 0.72, 0.30),
    "food": (0.55, 0.85, 0.45),
    "drink": (0.45, 0.78, 0.95),
    "heal40": (0.95, 0.40, 0.42),
    "heal15": (0.95, 0.55, 0.55),
    "speed": (0.80, 0.55, 0.95),
    "gift": (0.95, 0.70, 0.85),
    "read": (0.80, 0.80, 0.85),
    "tool": (0.75, 0.75, 0.55),
    "cosmetic": (0.85, 0.70, 0.95),
    "service": (0.70, 0.72, 0.78),
    "luxury": (0.98, 0.84, 0.35),
    "phone": (0.35, 0.55, 0.95),
}


class Inventory:
    def __init__(self):
        self.slots = [None] * config.INVENTORY_SLOTS
        self.selected = 0

    # ------------------------------------------------------------------ data
    def add(self, name: str, kind: str, effect: float = 0.0, count: int = 1) -> int:
        """Add items; returns the new stack count in the slot (0 = full)."""
        for slot in self.slots:
            if slot is not None and slot["id"] == name:
                slot["count"] = min(99, slot["count"] + count)
                return slot["count"]
        for i, slot in enumerate(self.slots):
            if slot is None:
                self.slots[i] = {
                    "id": name, "name": name, "label": name[:2], "kind": kind,
                    "effect": float(effect), "count": min(99, count),
                    "color": KIND_COLORS.get(kind, (0.8, 0.8, 0.8)),
                }
                return self.slots[i]["count"]
        return 0

    def take_one(self, index: int):
        slot = self.slots[index]
        if slot is None:
            return None
        slot["count"] -= 1
        if slot["count"] <= 0:
            self.slots[index] = None
        return slot

    def count(self, name: str) -> int:
        return sum(s["count"] for s in self.slots if s is not None and s["id"] == name)

    def total_items(self) -> int:
        return sum(s["count"] for s in self.slots if s is not None)

    def used_slots(self) -> int:
        return sum(1 for s in self.slots if s is not None)

    def bottle_count(self) -> int:
        return self.count("空瓶子")

    def remove_bottles(self, n: int) -> int:
        left = n
        for i, slot in enumerate(self.slots):
            if slot is None or slot["id"] != "空瓶子":
                continue
            take = min(slot["count"], left)
            slot["count"] -= take
            left -= take
            if slot["count"] <= 0:
                self.slots[i] = None
            if left <= 0:
                break
        return n - left

    def to_save(self):
        return [dict(s) for s in self.slots if s is not None]

    def from_save(self, data):
        self.slots = [None] * config.INVENTORY_SLOTS
        if not isinstance(data, list):
            return
        for i, it in enumerate(data[: config.INVENTORY_SLOTS]):
            try:
                self.slots[i] = {
                    "id": it["id"], "name": it["name"], "label": it.get("label", it["name"][:2]),
                    "kind": it.get("kind", "gift"), "effect": float(it.get("effect", 0)),
                    "count": int(it.get("count", 1)),
                    "color": tuple(it.get("color", KIND_COLORS.get(it.get("kind", "gift"), (0.8, 0.8, 0.8)))),
                }
            except Exception:
                continue

    # ------------------------------------------------------------------ use
    def use(self, index: int, player) -> str:
        slot = self.slots[index]
        if slot is None:
            return "这一格是空的"
        kind = slot["kind"]
        name = slot["name"]
        if kind == "bottle":
            return f"空瓶子 ×{slot['count']} · 拿到废品回收站卖钱"
        if kind == "food":
            player.hunger = min(100.0, player.hunger + max(4.0, slot["effect"]))
            self.take_one(index)
            return f"吃下 {name} · 饱食 +{slot['effect']:.0f}"
        if kind == "drink":
            add = max(3.0, slot["effect"] * 0.5)
            player.hunger = min(100.0, player.hunger + add)
            self.take_one(index)
            return f"喝下 {name} · 解渴 +{add:.0f}"
        if kind == "heal40":
            player.hp = min(100.0, player.hp + 40)
            self.take_one(index)
            return f"使用 {name} · HP +40"
        if kind == "heal15":
            player.hp = min(100.0, player.hp + 15)
            self.take_one(index)
            return f"使用 {name} · HP +15"
        return f"{name} 现在用不上"
