# -*- coding: utf-8 -*-
"""Headless tests for save/load: fields, atomic write, truncation salvage, backup."""
import sys
import json
import pathlib
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import numpy as np
from arica import app as appmod
from arica.inventory import Inventory


class Player:
    def __init__(self):
        self.pos = np.array([60.0, 0.0, 90.0], dtype="f4")
        self.money = 321.5
        self.hp = 88.0
        self.hunger = 42.0
        self.yaw = 1.25

    @property
    def map_pos(self):
        return (self.pos[0] / 3.0, self.pos[2] / 3.0)


class Bottles:
    def __init__(self):
        self.taken = set()


def make_app(tmpdir):
    f = appmod.GameApp.__new__(appmod.GameApp)
    f.player = Player()
    f.mode = "city"
    f.return_pos = None
    f.house_owned = True
    f.owned_dlc = {"shadow_bundle"}
    f.ticket = True
    f.toast = ""
    f.toast_timer = 0.0
    f.autosave_timer = 7.0
    f.account = "tester"
    f.money = 100.0
    f.hp = 100.0
    f.hunger = 100.0
    f.minimap = True
    f.inventory = Inventory()
    f.inventory.add("面包", "food", 18.0, 2)
    f.bottles = Bottles()
    f.bottles.taken = {"x1", "x2"}
    f._save_path = lambda: str(pathlib.Path(tmpdir) / "save_tester.json")
    f._save_warning = False
    return f


def check(f, label):
    path = pathlib.Path(f._save_path())
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["money"] == 321.5, data
    assert data["pos"] == [20.0, 30.0], data
    assert data["house"] is True
    assert data["inv"], data
    assert data["bottles"] == ["x1", "x2"]
    print("ok write", label, "money", data["money"], "pos", data["pos"], "inv", len(data["inv"]))


def main():
    with tempfile.TemporaryDirectory() as td:
        f = make_app(td)
        assert f._write_save(silent=True)
        check(f, "basic")
        assert pathlib.Path(f._save_path() + ".bak").exists() is False  # first write: no previous

        # second write creates backup
        f.player.money = 400.0
        assert f._write_save(silent=True)
        assert pathlib.Path(f._save_path() + ".bak").exists()

        # indoor save uses street position
        f.mode = "interior"
        f.return_pos = np.array([12.0, 0.0, 34.0], dtype="f4")
        f.player.pos = np.array([1.0, 0.0, 2.0], dtype="f4")
        assert f._write_save(silent=True)
        data = json.loads(pathlib.Path(f._save_path()).read_text(encoding="utf-8"))
        assert data["pos"] == [4.0, 11.33], data
        print("ok indoor street pos", data["pos"])

        # truncate the file -> salvage load
        p = pathlib.Path(f._save_path())
        text = p.read_text(encoding="utf-8")
        p.write_text(text[: text.index('"pos"') + 24], encoding="utf-8")
        g = make_app(td)
        g._save_path = f._save_path
        ok = g._load_save(force=True)
        print("salvage load:", ok, g.money, g.hp, g.house_owned, g._save_warning)
        assert ok and g.money == 400.0 and g.house_owned is True

        # fully corrupt main -> backup fallback
        p.write_text("not json at all", encoding="utf-8")
        h = make_app(td)
        h._save_path = f._save_path
        ok = h._load_save(force=True)
        print("backup load:", ok, h.money)
        assert ok and h.money == 400.0
    print("ALL SAVE TESTS PASSED")


if __name__ == "__main__":
    main()
