"""
出发城市 + 目的地区域/城市数据
每个城市包含：中文名、国家、携程城市代码、经纬度（用于地图标注）
"""

ORIGINS = [
    {"city": "北京", "code": "bjs", "lat": 39.9, "lng": 116.4},
    {"city": "上海", "code": "sha", "lat": 31.2, "lng": 121.5},
    {"city": "广州", "code": "can", "lat": 23.1, "lng": 113.3},
    {"city": "深圳", "code": "szx", "lat": 22.5, "lng": 114.1},
    {"city": "成都", "code": "ctu", "lat": 30.6, "lng": 104.1},
    {"city": "杭州", "code": "hgh", "lat": 30.3, "lng": 120.2},
]

REGIONS = {
    "欧洲": [
        {"city": "罗马", "country": "意大利", "code": "rom", "flag": "🇮🇹", "lat": 41.9, "lng": 12.5},
        {"city": "米兰", "country": "意大利", "code": "mil", "flag": "🇮🇹", "lat": 45.5, "lng": 9.2},
        {"city": "巴黎", "country": "法国", "code": "par", "flag": "🇫🇷", "lat": 48.9, "lng": 2.4},
        {"city": "马德里", "country": "西班牙", "code": "mad", "flag": "🇪🇸", "lat": 40.4, "lng": -3.7},
        {"city": "巴塞罗那", "country": "西班牙", "code": "bcn", "flag": "🇪🇸", "lat": 41.4, "lng": 2.2},
        {"city": "雅典", "country": "希腊", "code": "ath", "flag": "🇬🇷", "lat": 37.9, "lng": 23.7},
        {"city": "伦敦", "country": "英国", "code": "lon", "flag": "🇬🇧", "lat": 51.5, "lng": -0.1},
        {"city": "阿姆斯特丹", "country": "荷兰", "code": "ams", "flag": "🇳🇱", "lat": 52.4, "lng": 4.9},
        {"city": "法兰克福", "country": "德国", "code": "fra", "flag": "🇩🇪", "lat": 50.1, "lng": 8.7},
        {"city": "维也纳", "country": "奥地利", "code": "vie", "flag": "🇦🇹", "lat": 48.2, "lng": 16.4},
    ],
    "东南亚": [
        {"city": "曼谷", "country": "泰国", "code": "bkk", "flag": "🇹🇭", "lat": 13.8, "lng": 100.5},
        {"city": "新加坡", "country": "新加坡", "code": "sin", "flag": "🇸🇬", "lat": 1.4, "lng": 103.8},
        {"city": "吉隆坡", "country": "马来西亚", "code": "kul", "flag": "🇲🇾", "lat": 3.1, "lng": 101.7},
        {"city": "巴厘岛", "country": "印尼", "code": "dps", "flag": "🇮🇩", "lat": -8.7, "lng": 115.2},
        {"city": "清迈", "country": "泰国", "code": "cnx", "flag": "🇹🇭", "lat": 18.8, "lng": 98.9},
        {"city": "河内", "country": "越南", "code": "han", "flag": "🇻🇳", "lat": 21.0, "lng": 105.8},
    ],
    "日韩": [
        {"city": "东京", "country": "日本", "code": "tyo", "flag": "🇯🇵", "lat": 35.7, "lng": 139.7},
        {"city": "大阪", "country": "日本", "code": "osa", "flag": "🇯🇵", "lat": 34.7, "lng": 135.5},
        {"city": "首尔", "country": "韩国", "code": "sel", "flag": "🇰🇷", "lat": 37.6, "lng": 127.0},
        {"city": "济州岛", "country": "韩国", "code": "cju", "flag": "🇰🇷", "lat": 33.5, "lng": 126.5},
        {"city": "名古屋", "country": "日本", "code": "ngo", "flag": "🇯🇵", "lat": 35.2, "lng": 136.9},
    ],
}


def get_all_destinations():
    """返回所有目的地的扁平列表"""
    all_cities = []
    for region, cities in REGIONS.items():
        for city in cities:
            all_cities.append({**city, "region": region})
    return all_cities


def get_destinations_by_codes(codes):
    """根据城市代码列表返回对应城市信息"""
    all_cities = get_all_destinations()
    return [c for c in all_cities if c["code"] in codes]
