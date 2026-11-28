import pathlib
p = pathlib.Path("src/arica/config.py")
s = p.read_text(encoding="utf-8")
s = s.replace('GAME_VERSION = "0.1.0v"', 'GAME_VERSION = "0.2.0v"')
s = s.replace('SAVE_VERSION = 1', 'SAVE_VERSION = 2')
s = s.replace('''START_MONEY = 120.0''','''# ---- 0.2.0: inventory, bottles and recycling ----
INVENTORY_SLOTS = 9
BOTTLE_CHANCE = 0.60          # 60% of street bottle spots actually spawn
BOTTLE_SELL_PRICE = 1.00
RECYCLE_SPACING_M = 10000.0   # one recycling station every 10 km

START_MONEY = 120.0''')
p.write_text(s, encoding="utf-8")
print("ok")
