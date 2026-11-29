"""Static configuration: version, DLC catalogue, quality presets, balance."""
from __future__ import annotations

GAME_NAME = "Arica Kingdom"
GAME_VERSION = "4.1.10v"
GAME_PRICE_VTX = "750.00"
SAVE_VERSION = 3

# Map scale: the map data uses its own "map units" as given in the design document.
# One map unit equals WORLD_SCALE metres in the 3D world.
WORLD_SCALE = 3.0
MAP_EXTENT = 2067.0  # half-size of the 154 km^2 territory in map units (12.4 km across)

# The three graphics presets required by the design.
QUALITY = {
    # LOW: everything that can be turned off is off. 50 m bubble, half resolution,
    # no shadows / bloom / light pools / reflections, sparse street furniture.
    "low": {
        "label": "低配",
        "radius": 50.0,
        "detail_radius": 50.0,
        "render_scale": 0.45,
        "bloom": False,
        "glow": False,
        "shadows": False,
        "reflections": False,
        "fog_density": 0.013,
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
        "render_scale": 0.85,
        "bloom": True,
        "glow": True,
        "shadows": True,
        "reflections": True,
        "fog_density": 0.0062,
        "npc_radius": 100.0,
        "npc_count": 20,
        "fps_cap": 75,
        "fov": 66.0,
        "density": 0.8,
        "lod": 1,
        "shadow_size": 1024,
    },
    # HIGH: top tier - supersampled, 2 km draw, full detail, dense street life.
    "high": {
        "label": "顶配",
        "radius": 300.0,
        "detail_radius": 200.0,
        "render_scale": 0.7,
        "bloom": False,
        "glow": True,
        "shadows": False,
        "reflections": False,
        "fog_density": 0.0011,
        "npc_radius": 220.0,
        "npc_count": 8,
        "fps_cap": 200,
        "fov": 64.0,
        "density": 0.7,
        "lod": 2,
        "shadow_size": 512,
    },
}

DLC = {
    "arica-kingdom-dlc-lighting-bundle": {
        "name": "Arica Kingdom 光影同捆包",
        "price": "200.00",
        "original_price": "210.00",
        "bundle": ["arica-kingdom-dlc-raytracing", "arica-kingdom-dlc-shadows"],
        "where": "Vitual XRing 商店、游戏内",
        "desc": "同捆包：包含光追与影子支持，比单独购买省 10.00 VTX。",
    },
    "arica-kingdom-dlc-raytracing": {
        "name": "Arica Kingdom 光追",
        "price": "200.00",
        "original_price": "",
        "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内",
        "desc": "实时反射与更高质量的光照。",
    },
    "arica-kingdom-dlc-shadows": {
        "name": "Arica Kingdom 影子支持",
        "price": "10.00",
        "original_price": "",
        "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内",
        "desc": "动态阴影与接触阴影。",
    },
    "arica-kingdom-dlc-resort-island": {
        "name": "APRICTRA 度假岛",
        "price": "750.00",
        "original_price": "1000.00",
        "where": "Vitual XRing 商店、游戏内",
        "desc": "5 km² 度假岛：沙滩、50 家酒店、泳池与海景；手机 APP 购票 $30、酒店 $75/天。",
    },
    "arica-kingdom-dlc-district-bundle": {
        "name": "伊吾市扩展地区同捆包",
        "price": "175.00",
        "original_price": "200.00",
        "bundle": ["arica-kingdom-dlc-district-sanzhe", "arica-kingdom-dlc-district-yute",
                   "arica-kingdom-dlc-district-larst-upper", "arica-kingdom-dlc-district-larst-lower"],
        "where": "Vitual XRing 商店、游戏内",
        "desc": "叁哲区 127 km²、雨特区 138 km²、拉尔斯特上旗 33 km²、下旗 25 km²，共省 25 VTX。",
    },
    "arica-kingdom-dlc-metro-collection": {
        "name": "地铁号线集合",
        "price": "2250.00",
        "original_price": "2500.00",
        "bundle": [
            "arica-kingdom-dlc-metro-2", "arica-kingdom-dlc-metro-3",
            "arica-kingdom-dlc-metro-4", "arica-kingdom-dlc-metro-5",
            "arica-kingdom-dlc-metro-6", "arica-kingdom-dlc-metro-7",
        ],
        "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内",
        "desc": "一次解锁 2–6 号线全部线路，比单买省 250.00 VTX。",
    },
    "arica-kingdom-dlc-metro-7": {"name": "7号线地铁", "price": "500.00", "original_price": "", "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内", "desc": "7号线地铁 · 含度假岛站"},
    "arica-kingdom-dlc-metro-2": {"name": "2号线地铁", "price": "500.00", "original_price": "", "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内", "desc": "2号线地铁。"},
    "arica-kingdom-dlc-metro-3": {"name": "3号线地铁", "price": "500.00", "original_price": "", "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内", "desc": "3号线地铁。"},
    "arica-kingdom-dlc-metro-4": {"name": "4号线地铁", "price": "500.00", "original_price": "", "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内", "desc": "4号线地铁。"},
    "arica-kingdom-dlc-metro-5": {"name": "5号线地铁", "price": "500.00", "original_price": "", "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内", "desc": "5号线地铁。"},
    "arica-kingdom-dlc-metro-6": {"name": "6号线地铁", "price": "500.00", "original_price": "", "where": "Vitual XRing 商店（同捆包、独立发售）、游戏内", "desc": "6号线地铁。"},
    "arica-kingdom-dlc-district-sanzhe": {"name": "伊吾市叁哲区 [即将推出]", "price": "50.00", "original_price": "", "where": "Vitual XRing 商店、游戏内", "desc": "伊吾市叁哲区 · 即将推出"},
    "arica-kingdom-dlc-district-yute": {"name": "伊吾市雨特区 [即将推出]", "price": "50.00", "original_price": "", "where": "Vitual XRing 商店、游戏内", "desc": "伊吾市雨特区 · 即将推出"},
    "arica-kingdom-dlc-district-larst-upper": {"name": "伊吾市拉尔斯特上旗 [即将推出]", "price": "50.00", "original_price": "", "where": "Vitual XRing 商店、游戏内", "desc": "伊吾市拉尔斯特上旗 · 即将推出"},
    "arica-kingdom-dlc-district-larst-lower": {"name": "伊吾市拉尔斯特下旗 [即将推出]", "price": "50.00", "original_price": "", "where": "Vitual XRing 商店、游戏内", "desc": "伊吾市拉尔斯特下旗 · 即将推出"},
}

# Items whose "where" is "无" are implemented as reserved content and cannot be bought.
FOR_SALE = [k for k, v in DLC.items() if v["where"] not in ("无", "即将推出")]

# ---- 0.2.0: inventory, bottles and recycling ----
INVENTORY_SLOTS = 9
BOTTLE_CHANCE = 0.60          # 60% of street bottle spots actually spawn
BOTTLE_SELL_PRICE = 1.00
RECYCLE_SPACING_M = 10000.0   # one recycling station every 10 km

START_MONEY = 120.0
START_HP = 100.0
START_HUNGER = 100.0
HOUSE_PRICE = 100.0
METRO_FARE = 1.0
BIKE_RATE_PER_MIN = 1.5
CASHIER_PAY = 10.0
CASHIER_MINUTES = 5
PROMOTER_PAY = 5.0
PROMOTER_MINUTES = 5
