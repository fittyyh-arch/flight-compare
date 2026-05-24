"""
携程航班价格抓取核心模块
使用 Playwright 从携程单程搜索页面提取最低价格
支持扫码登录 + Cookie 持久化
"""
import os
import re
import time
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

COOKIE_FILE = Path(__file__).parent / ".ctrip_cookies.json"


def save_cookies(context):
    cookies = context.cookies()
    COOKIE_FILE.write_text(json.dumps(cookies, ensure_ascii=False))


def load_cookies(context):
    if COOKIE_FILE.exists():
        cookies = json.loads(COOKIE_FILE.read_text())
        context.add_cookies(cookies)
        return True
    return False


def ensure_login(context, page):
    """检查是否已登录，未登录则弹出浏览器让用户扫码"""
    page.goto("https://flights.ctrip.com", timeout=15000, wait_until='domcontentloaded')
    time.sleep(3)

    text = page.inner_text('body')
    if '登录' in text[:500] and '我的订单' not in text[:500]:
        print("\n  ⚠️  需要登录携程账号")
        print("  📱 请在弹出的浏览器窗口中扫码登录")
        print("  ⏳ 登录成功后会自动继续...\n")

        # 点击登录按钮
        try:
            login_btn = page.query_selector('text=登录')
            if login_btn:
                login_btn.click()
                time.sleep(2)
        except:
            pass

        # 等待用户登录（最多等120秒）
        for i in range(60):
            time.sleep(2)
            try:
                text = page.inner_text('body')
                if '我的订单' in text or '退出' in text or '个人中心' in text:
                    print("  ✅ 登录成功！")
                    save_cookies(context)
                    return True
            except:
                pass

        print("  ❌ 登录超时，将尝试无登录模式继续")
        return False

    save_cookies(context)
    return True


def extract_min_price(page):
    """
    从携程航班列表提取最低价格
    策略：排除顶部低价日历，只取航班列表中的价格
    """
    text = page.inner_text('body')

    # 方法1：找到航班列表的分界标记
    # 携程页面结构：日历条 → 筛选栏（含税价/起抵时间/航空公司） → 航班列表
    markers = ['含税价', '起抵时间', '航空公司', '总时长', '更多排序']
    split_pos = 0
    for marker in markers:
        pos = text.find(marker)
        if pos > 0:
            split_pos = max(split_pos, pos)

    if split_pos > 0:
        flight_section = text[split_pos:]
    else:
        # 如果找不到标记，跳过前500字符（通常是日历区域）
        flight_section = text[500:]

    # 从航班列表区域提取价格
    prices = re.findall(r'[¥￥]\s*([\d,]+)', flight_section)
    valid = sorted(set(
        int(p.replace(',', '')) for p in prices
        if 1500 <= int(p.replace(',', '')) <= 30000
    ))

    # 如果航班区域没找到，回退到全页面（但提高下限过滤日历低价）
    if not valid:
        prices = re.findall(r'[¥￥]\s*([\d,]+)', text)
        valid = sorted(set(
            int(p.replace(',', '')) for p in prices
            if 2500 <= int(p.replace(',', '')) <= 30000
        ))

    return valid[0] if valid else None


def search_flights(origin_code, destinations, depart_date, return_date, on_progress=None):
    """
    搜索多个目的地的去程和返程最低价

    Args:
        origin_code: 出发城市携程代码 (如 'bjs')
        destinations: 目的地城市列表
        depart_date: 出发日期 'YYYY-MM-DD'
        return_date: 返程日期 'YYYY-MM-DD'
        on_progress: 回调函数 fn(result_dict)

    Returns:
        list of results with prices
    """
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
            viewport={'width': 1440, 'height': 900}
        )

        # 加载已保存的 cookies
        load_cookies(context)

        page = context.new_page()

        # 确保已登录
        ensure_login(context, page)

        for dest in destinations:
            out_price = None
            ret_price = None
            error = None

            try:
                # 去程
                page.goto(
                    f"https://flights.ctrip.com/online/list/oneway-{origin_code}-{dest['code']}?depdate={depart_date}",
                    timeout=25000, wait_until='domcontentloaded'
                )
                time.sleep(10)
                out_price = extract_min_price(page)

                # 返程
                page.goto(
                    f"https://flights.ctrip.com/online/list/oneway-{dest['code']}-{origin_code}?depdate={return_date}",
                    timeout=25000, wait_until='domcontentloaded'
                )
                time.sleep(10)
                ret_price = extract_min_price(page)
            except Exception as e:
                error = str(e)

            total = (out_price + ret_price) if (out_price and ret_price) else None
            result = {**dest, "out": out_price, "ret": ret_price, "total": total, "error": error}
            results.append(result)

            if on_progress:
                on_progress(result)

        browser.close()

    return results
