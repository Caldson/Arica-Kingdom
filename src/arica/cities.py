# -*- coding: utf-8 -*-
"""7.0.0 multi-city registry (data first; terrain generation lands next)."""
CITIES = {
    "yukeers": {"name": "于科尔斯市", "districts": [
        ("迈德尔区", 133, None), ("尼亚区", 192, None), ("科亚德斯区", 134, None),
        ("马尼尔区", 187, None), ("尼尔盾区", 215, "arica-kingdom-dlc-nieldun"),
        ("武雅区", 198, None)]},
    "yama": {"name": "亚马市", "districts": [
        ("库尔区", 155, "arica-kingdom-dlc-kur"), ("库奇区", 96, None),
        ("亚马德尔斯顿科", 77, None), ("司尔底区", 102, None),
        ("叁曲伊利区", 188, None)]},
    "desi": {"name": "德斯伊省", "districts": [
        ("叁启德思路特市", 0, "coming"), ("其呗区", 93, "coming"), ("格林区", 177, "coming")]},
    "siqi": {"name": "四奇市", "districts": [
        ("罗琳区", 95, None), ("纳贝尔", 173, "coming")]},
    "texas": {"name": "德克萨斯市", "districts": [
        ("玉器萨尔区", 759, "arica-kingdom-dlc-texas"), ("武艺区", 837, "arica-kingdom-dlc-texas"),
        ("郭玉区", 942, "arica-kingdom-dlc-texas")], "unlock_code": "CHARGOCCTVOBE", "price": "5000.00"},
    "kurdo": {"name": "库尔多阿瑞萨国际交流市", "bundle": "arica-kingdom-dlc-kurdo-bundle",
              "bundle_price": "1150.00", "bundle_original": "1400.00", "districts": [
        ("呗尔敬区", 572, "arica-kingdom-dlc-kurdo-berugin"),
        ("五伦哥区", 673, "arica-kingdom-dlc-kurdo-wurngo"),
        ("雅马哈区", 676, "arica-kingdom-dlc-kurdo-yamaha"),
        ("格伦别区", 523, "arica-kingdom-dlc-kurdo-golunber"),
        ("雨珂伊区", 533, "arica-kingdom-dlc-kurdo-yuki"),
        ("贝尔区", 735, "arica-kingdom-dlc-kurdo-bern"),
        ("马德里亚区", 742, "arica-kingdom-dlc-kurdo-mardarina")]},
}

def district_count():
    return sum(len(c["districts"]) for c in CITIES.values())

def total_area():
    return sum(a for c in CITIES.values() for _, a, _ in c["districts"])


TOTAL_POIS = {"neighborhood": 9782, "school": 1267, "shop": 8723, "recycle": 17491}
TOTAL_AREA = total_area()

def district_counts(area):
    if area <= 0:
        return {k: 0 for k in TOTAL_POIS}
    return {k: max(0, round(v * area / TOTAL_AREA)) for k, v in TOTAL_POIS.items()}
