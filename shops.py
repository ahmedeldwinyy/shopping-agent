import json, re, time, httpx
from playwright.sync_api import sync_playwright

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


CHALLENGE = ["just a moment", "\u0627\u0644\u062a\u062d\u0642\u0642 \u0645\u0646 \u0627\u0644\u0623\u0645\u0627\u0646",
             "cf-browser-verification", "challenge-platform", "ray id", "access denied",
             "are you a robot", "captcha"]


def challenge_marker(html):
    low = html.lower()
    for marker in CHALLENGE:
        if marker in low:
            return marker
    return None


def digits(text):
    if not text:
        return None
    out = "".join(ch for ch in text.translate(AR_DIGITS) if ch.isdigit() or ch == ".")
    return out or None


def btech(url):
    html = httpx.get(url, headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.9"},
                     follow_redirects=True, timeout=30).text
    title = re.search(r'<meta[^>]+property="og:title"[^>]+content="([^"]+)"', html)
    m = re.search(r'"priceCurrency"\s*:\s*"([A-Z]{3})"\s*,\s*"price"\s*:\s*([\d.]+)', html)
    stock = re.search(r'"availability"\s*:\s*"([^"]+)"', html)
    return {
        "source": "btech",
        "name": title.group(1) if title else None,
        "price": m.group(2) if m else None,
        "currency": m.group(1) if m else None,
        "stock": stock.group(1).rsplit("/", 1)[-1] if stock else None,
        "url": url,
    }


def ld_json_price(blocks):
    for raw in blocks:
        try:
            data = json.loads(raw)
        except Exception:
            continue
        items = data if isinstance(data, list) else [data]
        for item in items:
            if not isinstance(item, dict):
                continue
            offers = item.get("offers")
            if isinstance(offers, list):
                offers = offers[0] if offers else None
            if isinstance(offers, dict):
                price = offers.get("price") or offers.get("lowPrice")
                if price:
                    return str(price), offers.get("priceCurrency"), offers.get("availability")
            if item.get("price"):
                return str(item["price"]), item.get("priceCurrency"), None
    return None, None, None


def amazon(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(locale="en-US")
        page.goto(url, timeout=60000, wait_until="domcontentloaded")
        time.sleep(2)
        html = page.content()
        marker = challenge_marker(html)
        if marker:
            browser.close()
            return {"source": "amazon", "name": None, "price": None, "currency": None,
                    "stock": None, "url": url, "error": "blocked: " + marker}
        title = None
        if page.locator("#productTitle").count():
            title = page.locator("#productTitle").first.inner_text().strip()
        if not title:
            title = page.title()
        price = None
        if page.locator(".a-price-whole").count():
            price = digits(page.locator(".a-price-whole").first.inner_text())
        stock = None
        if page.locator("#availability").count():
            txt = page.locator("#availability").first.inner_text().lower()
            stock = "InStock" if ("in stock" in txt or "متوفر" in txt) else "OutOfStock"
        browser.close()
    return {
        "source": "amazon",
        "name": title,
        "price": price,
        "currency": "EGP",
        "stock": stock,
        "url": url,
    }


def jumia(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(locale="ar-EG")
        page.goto(url, timeout=60000, wait_until="domcontentloaded")
        time.sleep(3)
        html = page.content()
        marker = challenge_marker(html)
        if marker:
            browser.close()
            return {"source": "jumia", "name": None, "price": None, "currency": None,
                    "stock": None, "url": url, "error": "blocked: " + marker}
        title = page.title()
        if page.locator("h1").count():
            title = page.locator("h1").first.inner_text().strip()
        blocks = page.eval_on_selector_all(
            "script[type='application/ld+json']", "els => els.map(e => e.textContent)")
        price, currency, availability = ld_json_price(blocks)
        if not price:
            for sel in [".prc", "[data-price]", ".price"]:
                if page.locator(sel).count():
                    price = digits(page.locator(sel).first.inner_text())
                    if price:
                        break
        if not price:
            m = re.search(r'"price"\s*:\s*"?([\d.]+)', html)
            price = m.group(1) if m else None
        stock = None
        if availability:
            stock = "InStock" if "InStock" in availability else "OutOfStock"
        browser.close()
    return {
        "source": "jumia",
        "name": title,
        "price": price,
        "currency": currency or "EGP",
        "stock": stock,
        "url": url,
        "error": None if price else ("empty page" if not title else "no price found"),
    }


CONNECTORS = {
    "btech.com": btech,
    "amazon.eg": amazon,
    "jumia.com.eg": jumia,
}


def fetch(url):
    for domain, fn in CONNECTORS.items():
        if domain in url:
            return fn(url)
    raise SystemExit("no connector for this store: " + url)
