"""Menu screens: title, pause, shop, DLC store, jobs, property, metro ticket, help."""
from __future__ import annotations

import math

from . import config
from . import world as W

F32 = float


class Screen:
    def __init__(self, sid, title, items, footer="", detail=None, kind="list"):
        self.id = sid
        self.title = title
        self.items = items          # list of dicts: label, sub, action, price, disabled
        self.footer = footer
        self.detail = detail
        self.sel = 0
        self.kind = kind
        self.scroll = 0

    def move(self, d):
        if not self.items:
            return
        n = len(self.items)
        for _ in range(n):
            self.sel = (self.sel + d) % n
            if not self.items[self.sel].get("disabled"):
                return

    def current(self):
        if not self.items:
            return None
        return self.items[self.sel]


class Screens:
    def __init__(self):
        self.screen = None
        self.rects = []

    def open(self, screen: Screen):
        self.screen = screen
        self.rects = []
        # select first enabled
        if screen.items:
            screen.sel = 0
            while screen.items and screen.items[screen.sel].get("disabled"):
                screen.sel = (screen.sel + 1) % len(screen.items)

    def close(self):
        self.screen = None
        self.rects = []

    def is_open(self):
        return self.screen is not None

    def move(self, d):
        if self.screen:
            self.screen.move(d)

    def draw(self, ui, app):
        s = self.screen
        if s is None:
            return
        w, h = ui.w, ui.h
        self.rects = []
        ui.rect(0, 0, w, h, (0.01, 0.02, 0.04, 0.55))
        pw, ph = 620, 600
        px, py = w / 2 - pw / 2, h / 2 - ph / 2
        ui.panel(px, py, pw, ph, (0.035, 0.045, 0.065, 0.96), 16)
        ui.rect(px, py, pw, 3, (0.35, 0.62, 0.95, 0.9), 1)
        ui.text(s.title, px + 30, py + 24, 22, (1.0, 0.92, 0.72, 1.0), bold=True, shadow=False)
        if getattr(app, "player", None) is not None:
            ui.text(f"$ {app.player.money:,.2f}", px + pw - 30, py + 30, 16, (0.55, 0.95, 0.65, 1.0),
                    align="right", shadow=False)
        list_top = py + 76
        row_h = 42
        max_rows = 9
        start = 0
        if len(s.items) > max_rows:
            start = max(0, min(s.sel - max_rows // 2, len(s.items) - max_rows))
        for idx in range(start, min(len(s.items), start + max_rows)):
            item = s.items[idx]
            y = list_top + (idx - start) * (row_h + 4)
            sel = idx == s.sel
            disabled = item.get("disabled")
            bg = (0.12, 0.20, 0.32, 0.98) if sel else (0.06, 0.08, 0.11, 0.92)
            ui.rect(px + 24, y, pw - 48, row_h, bg, 8)
            if sel:
                ui.rect(px + 24, y, 4, row_h, (0.35, 0.75, 1.0, 1.0), 2)
            col = (0.45, 0.48, 0.55, 0.85) if disabled else ((1, 1, 1, 1) if sel else (0.78, 0.83, 0.9, 1))
            ui.text(item.get("label", ""), px + 44, y + 8, 16, col, bold=sel, shadow=False)
            sub = item.get("sub", "")
            if sub:
                ui.text(sub, px + 44, y + 27, 11, (0.55, 0.62, 0.72, 0.95), shadow=False)
            if item.get("price") is not None:
                price = item["price"]
                ui.text(price, px + pw - 44, y + 13, 15,
                        (0.55, 0.95, 0.65, 1) if not disabled else (0.5, 0.55, 0.6, 0.8),
                        align="right", shadow=False)
            self.rects.append((px + 24, y, pw - 48, row_h, idx))
        if s.detail:
            ui.text(s.detail, px + 30, py + ph - 92, 12, (0.62, 0.70, 0.82, 0.95),
                    max_width=pw - 60, shadow=False)
        ui.text(s.footer or "↑↓ 选择   Enter 确认   Esc 返回", px + 30, py + ph - 34, 12,
                (0.55, 0.62, 0.74, 0.9), shadow=False)

    def click(self, mx, my):
        for (x, y, w, h, idx) in self.rects:
            if x <= mx <= x + w and y <= my <= y + h:
                if self.screen and not self.screen.items[idx].get("disabled"):
                    self.screen.sel = idx
                    return idx
        return None


def title_screen(app):
    quality = config.QUALITY[app.preset]["label"]
    items = [
        {"label": "开始游戏", "sub": "伊甸路 · 出生点 (0, 0)", "action": "start"},
        {"label": f"画质：{quality}", "sub": "低配 50m / 中配 100m / 顶配 2km + 地铁", "action": "quality"},
        {"label": "DLC 商店", "sub": "光影同捆包 · 光追 · 影子支持", "action": "dlc"},
        {"label": "退出游戏", "action": "quit"},
    ]
    return Screen("title", "Arica Kingdom", items, footer="↑↓ 选择   Enter 确认",
                  detail=f"版本 {config.GAME_VERSION} · 伊吾市术枯区 · 154 平方公里开放城市")


def pause_screen(app):
    items = [
        {"label": "继续游戏", "action": "resume"},
        {"label": f"画质：{config.QUALITY[app.preset]['label']}", "sub": "F2 快速切换", "action": "quality"},
        {"label": "DLC 商店", "action": "dlc"},
        {"label": "设置", "action": "settings"},
        {"label": "充值", "sub": "$1 = 0.05 VTX · 打开 Vitual XRing 充值", "action": "topup"},
        {"label": "帮助与操作", "action": "help"},
        {"label": "保存游戏", "action": "save"},
        {"label": "保存并退出", "action": "quit"},
    ]
    return Screen("pause", "已暂停", items, footer="↑↓ 选择   Enter 确认   Esc 返回")


def dlc_screen(app):
    items = []
    for key in config.FOR_SALE:
        info = config.DLC[key]
        owned = key in app.owned_dlc
        items.append({
            "label": info["name"],
            "sub": info["desc"],
            "price": "已拥有" if owned else f"{info['price']} VTX",
            "action": "buy_dlc",
            "key": key,
            "disabled": owned,
        })
    items.append({"label": "关闭", "action": "close"})
    return Screen("dlc", "DLC 商店", items, footer="↑↓ 选择   Enter 购买   Esc 返回",
                  detail="光影同捆包包含光追 + 影子支持，省 10.00 VTX。购买后立即在游戏中生效。")


def shop_screen(app, shop, cashier_available=True):
    items = []
    for (name, price, hunger, kind) in shop.goods:
        items.append({
            "label": name,
            "sub": {"food": f"恢复饱食 +{hunger}", "drink": f"解渴 +{max(2, hunger // 2)}",
                    "heal40": "恢复生命 +40", "heal15": "恢复生命 +15",
                    "cosmetic": "收藏品", "read": "读物", "gift": "礼物",
                    "tool": "工具", "luxury": "奢侈品", "speed": "永久提升奔跑速度",
                    "service": "服务"}.get(kind, ""),
            "price": f"${price:.2f}",
            "action": "buy_goods",
            "good": (name, price, hunger, kind),
        })
    if cashier_available:
        items.append({"label": "应聘收银员", "sub": "工作 5 分钟，报酬 $10", "action": "job_cashier"})
    items.append({"label": "离开商店", "action": "close"})
    return Screen("shop", shop.name, items, footer="↑↓ 选择   Enter 购买   Esc 离开",
                  detail=f"{shop.kind} · 可花 $ 购买商品。当前余额见右上角。")


def job_screen(app, poi):
    items = [
        {"label": "开始超市宣传员工作", "sub": "在附近派发传单 5 分钟，报酬 $5", "action": "work_promoter"},
        {"label": "离开", "action": "close"},
    ]
    return Screen("job", poi.name, items, footer="↑↓ 选择   Enter 确认   Esc 离开",
                  detail="宣传员招募处：工作满 5 分钟发放 $5，可提前结束按比例结算。")


def property_screen(app):
    owned = app.house_owned
    target = getattr(app, "property_target", "东河小区") or "东河小区"
    items = [
        {"label": f"{target} · 一居室", "sub": f"{target} 物业 · 可睡觉存档、储物",
         "price": "$100.00" if not owned else "已拥有", "action": "buy_house", "disabled": owned},
        {"label": "离开", "action": "close"},
    ]
    return Screen("property", "东河物业", items, footer="↑↓ 选择   Enter 确认   Esc 离开",
                  detail="花 $100 就能在东河小区买一套房子。有了房子，可以回去睡觉并保存进度。")


def ticket_screen(app):
    line = getattr(app, "current_line", 1)
    sts = [st.name for st in W.ALL_LINES.get(line, W.ALL_LINES[1])["stations"] if st.open]
    here = getattr(app, "current_station", "") or "-"
    items = [
        {"label": f"{line}号线单程票", "sub": f"当前站 {here} · $1.00", "price": "$1.00", "action": "buy_ticket"},
        {"label": f"查看{line}号线线路图", "action": "metro_map"},
        {"label": "离开", "action": "close"},
    ]
    return Screen("ticket", f"{line}号线 · 自动售票机", items,
                  footer="↑↓ 选择   Enter 确认   Esc 返回",
                  detail=f"{line}号线：" + " → ".join(sts) + "\n票价 $1 · 首末班 6:00–22:00")


def bus_screen(app):
    items = []
    for i, (name, x, z) in enumerate(W.BUS_STOPS):
        items.append({"label": name, "sub": f"公交 · 票价 $1.00", "price": "$1.00",
                      "action": "bus_ride", "stop": i})
    items.append({"label": "离开", "action": "close"})
    return Screen("bus", "公交车站", items, footer="↑↓ 选择   Enter 乘车   Esc 离开",
                  detail="全市公交线路互通，选择目的地后自动乘车前往。")


def vehicle_screen(app):
    items = []
    for name, speed, price in (
        ("自行车 · 1 m/s", 1.0, 10.0),
        ("自行车 · 2 m/s", 2.0, 20.0),
        ("电动车 · 5 m/s", 5.0, 50.0),
        ("电动车 · 10 m/s", 10.0, 100.0),
        ("雨琦车 · 60 km/h", 16.67, 50.0),
    ):
        items.append({"label": name, "sub": f"速度 {speed:.0f} m/s · 购买后按 V 骑行",
                      "price": f"${price:.2f}", "action": "buy_vehicle",
                      "vehicle": {"name": name, "speed": speed, "price": price}})
    items.append({"label": "离开", "action": "close"})
    return Screen("vehicle", "机动车店", items, footer="↑↓ 选择   Enter 购买   Esc 离开",
                  detail="买下的车会留在身上，按 V 上车/下车；骑行速度按车型生效。")


def topup_screen(app):
    items = []
    for usd in (1, 5, 10, 20, 25, 50, 100, 125, 150, 175, 200):
        items.append({"label": f"充值 ${usd}", "sub": f"到账 {usd * 0.05:.2f} VTX",
                      "price": f"{usd * 0.05:.2f} VTX", "action": "topup_amount",
                      "usd": usd})
    items.append({"label": "离开", "action": "close"})
    bal = getattr(app, "vtx_balance", None)
    if not getattr(app, "vtx_token", ""):
        bal_text = "未登录 VTX，无法检测"
    else:
        bal_text = "检测中…" if bal is None else f"{bal:.2f} VTX"
    return Screen("topup", "充值 · Vitual XRing", items, footer="↑↓ 选择   Enter 打开充值页   Esc 离开",
                  detail=f"当前余额：{bal_text} · 1 美元 = 0.05 VTX\n选择档位后会打开充值页，支付完成后游戏内会自动检测到账。")


def cities_screen(app):
    from . import cities as C
    items = []
    for key, city in C.CITIES.items():
        items.append({"label": city["name"],
                      "sub": f"{len(city['districts'])} 个区 · 点击选择",
                      "action": "travel_city", "city": key})
    items.append({"label": "关闭", "action": "close"})
    return Screen("cities", "城际交通 · 选择城市", items,
                  footer="↑↓ 选择   Enter 进入   Esc 关闭",
                  detail="伊吾市 ↔ 于科尔斯市 / 亚马市 / 四奇市 / 德克萨斯市 / 库尔多阿瑞萨国际交流市")


def districts_screen(app, city_key):
    from . import cities as C
    city = C.CITIES[city_key]
    items = []
    for name, area, dlc in city["districts"]:
        if dlc == "coming":
            sub = f"{area} km² · 即将推出"
        elif dlc:
            sub = f"{area} km² · DLC"
        else:
            sub = f"{area} km²"
        items.append({"label": name, "sub": sub, "action": "travel_district",
                      "city": city_key, "district": name, "area": area, "dlc": dlc})
    items.append({"label": "返回", "action": "travel_back"})
    return Screen("districts", f"{city['name']} · 选择区域", items,
                  footer="↑↓ 选择   Enter 前往   Esc 返回")


def settings_screen(app):
    caps = [30, 45, 60, 75, 100, 125, 150, 175, 200]
    dists = [50, 75, 100, 125, 150, 175, 200]
    items = [
        {"label": f"渲染距离：{int(app.preset_radius)} m", "sub": "50–200 m", "action": "set_distance"},
        {"label": f"FPS 上限：{app.fps_cap}",
         "sub": "30 低配 / 60 中配 / 150 顶配 / 200", "action": "set_fpscap"},
        {"label": f"全屏：{'是' if app.fullscreen else '否'}", "action": "toggle_fullscreen"},
        {"label": f"画面：{app.preset}", "sub": "低配 / 中配 / 顶配", "action": "cycle_quality"},
        {"label": f"渲染引擎：{getattr(app,'render_engine','OpenGL')}", "sub": "OpenGL / Pixel Art / Render Dragon", "action": "cycle_engine"},
        {"label": f"抗锯齿：{getattr(app,'aa_mode','自动')}", "action": "cycle_aa"},
        {"label": f"字体大小：{getattr(app,'font_size_label','默认')}", "action": "cycle_font"},
        {"label": f"GUI 大小：{getattr(app,'gui_scale_label','100%')}", "action": "cycle_gui"},
        {"label": "关闭", "action": "close"},
    ]
    return Screen("settings", "设置", items, footer="↑↓ 选择   Enter 切换   Esc 关闭",
                  detail="高级项：FPS 上限、渲染距离；改动立即生效")


def taxi_screen(app):
    p = app.player
    near = sorted(W.POIS, key=lambda q: (W.W(q.x) - p.pos[0]) ** 2 + (W.W(q.z) - p.pos[2]) ** 2)[:12]
    items = [{"label": "输入目的地（搜索名称）", "sub": "输入店名/站名/小区名后自动前往",
              "action": "taxi_search"}]
    if getattr(app, "taxi_dest", None) is not None:
        items.append({"label": f"前往已选：{app.taxi_dest.name}",
                      "sub": f"坐标 ({app.taxi_dest.x:.0f}, {app.taxi_dest.z:.0f}) · 按距离计价",
                      "action": "taxi_start_selected"})
    for poi in near:
        items.append({"label": poi.name, "sub": "打车前往 · 按距离计价", "action": "taxi_start", "poi": poi})
    items.append({"label": "关闭", "action": "close"})
    return Screen("taxi", "打车", items, footer="↑↓ 选择   Enter 出发   Esc 关闭",
                  detail="选择目的地；没有想要的？先在地图上搜索地点（M）。")


def resort_screen(app):
    owned = "arica-kingdom-dlc-resort-island" in app.owned_dlc
    items = [
        {"label": "购买门票 $30", "sub": "凭票进入 APRICTRA 度假岛", "price": "$30.00",
         "action": "buy_resort_ticket", "disabled": not owned},
        {"label": "预订酒店 $75 / 天", "sub": f"已预订 {app.resort_hotel_days} 天", "price": "$75.00",
         "action": "book_resort_hotel", "disabled": not owned},
        {"label": "查看度假岛 DLC", "action": "resort_dlc"},
        {"label": "关闭", "action": "close"},
    ]
    detail = "5 km² 度假岛：沙滩、50 家酒店、泳池、码头。" + ("" if owned else "\n需要先购买度假岛 DLC（750 VTX）。")
    return Screen("resort", "APRICTRA 度假岛", items, footer="↑↓ 选择   Enter 确认   Esc 关闭", detail=detail)


def phone_screen(app):
    items = [
        {"label": "电话", "sub": "拨打常用号码", "action": "phone_call"},
        {"label": "找职业", "sub": "查看可做的兼职", "action": "phone_jobs"},
        {"label": "打车", "sub": "搜索/选择目的地，第一人称乘车", "action": "phone_taxi"},
        {"label": "城际交通", "sub": "前往其他城市/区域", "action": "phone_cities"},
        {"label": "APRICTRA度假岛", "sub": "门票 / 酒店 / 岛屿信息", "action": "phone_resort"},
        {"label": "外卖", "sub": "点外卖（需要有房）", "action": "phone_food"},
        {"label": "接外卖单", "sub": "配送 2 分钟，完成得 $6.00", "action": "phone_delivery"},
        {"label": "收起手机", "action": "close"},
    ]
    return Screen("phone", "手机", items, footer="↑↓ 选择   Enter 打开   Esc 收起",
                  detail="手机 App：电话 / 找职业 / 外卖 / 接外卖单。")


def recycle_screen(app):
    n = app.inventory.bottle_count()
    total = n * config.BOTTLE_SELL_PRICE
    items = [
        {"label": f"出售全部空瓶子 ×{n}",
         "sub": f"{config.BOTTLE_SELL_PRICE:.2f} $/个 · 共 ${total:.2f}",
         "price": f"${total:.2f}" if n else "",
         "action": "sell_bottles", "disabled": n <= 0},
        {"label": "离开", "action": "close"},
    ]
    return Screen("recycle", "废品回收站", items, footer="↑↓ 选择   Enter 出售   Esc 离开",
                  detail="大街上 60% 的刷新点会出空瓶子；捡起来拿来这里卖，每个 $1.00。")


def map_screen(app):
    rows = []
    for n in sorted(W.ALL_LINES):
        sts = [st.name for st in W.ALL_LINES[n]["stations"] if st.open]
        unlocked = (n == 1) or (getattr(app, "_line_unlocked", lambda x: False)(n))
        tag = "" if unlocked else "（DLC 未购买）"
        rows.append(f"{n}号线{tag}：" + " → ".join(sts))
    items = [{"label": "返回", "action": "close"}]
    return Screen("map", "地铁线路图", items, footer="Enter / Esc 返回",
                  detail="\n".join(rows) + "\n\n票价 $1 · 6:00–22:00 · 2–6 号线需购买 DLC")
