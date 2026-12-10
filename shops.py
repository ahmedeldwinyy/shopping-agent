import re, sys, httpx
from playwright.sync_api import sync_playwright

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"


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


def amazon(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(locale="en-US")
        page.goto(url, timeout=60000, wait_until="domcontentloaded")
        title = page.title()
        price = None
        if page.locator(".a-price-whole").count():
            price = page.locator(".a-price-whole").first.inner_text().replace(",", "").split()[0]
        browser.close()
    return {
        "source": "amazon",
        "name": title,
        "price": price,
        "currency": "EGP",
        "stock": None,
        "url": url,
    }


CONNECTORS = {
    "btech.com": btech,
    "amazon.eg": amazon,
}


def fetch(url):
    for domain, fn in CONNECTORS.items():
        if domain in url:
            return fn(url)
    raise SystemExit("no connector for this store: " + url)


if True:
    for u in sys.argv[1:]:
        print(fetch(u))
