import re, time
from playwright.sync_api import sync_playwright
from shops import fetch


def search(query, limit=8):
    with sync_playwright() as p:
        b = p.chromium.launch(headless=False)
        pg = b.new_page(locale="ar-EG")
        pg.goto("https://btech.com/ar/", timeout=60000)
        time.sleep(3)
        box = pg.locator("input").first
        box.click()
        box.fill(query)
        box.press("Enter")
        time.sleep(6)
        loc = pg.locator("a[href*='/p/']")
        links = []
        for i in range(loc.count()):
            h = loc.nth(i).get_attribute("href")
            if h:
                u = "https://btech.com" + h if h.startswith("/") else h
                if u not in links:
                    links.append(u)
        b.close()
    return links[:limit]


def parse(name):
    if not name:
        return {"model": None, "storage": None, "ram": None, "sim": "?", "color": None}
    storage = re.search(r"سعة (\d+)", name)
    ram = re.search(r"رام (\d+)", name)
    if "شريحتين" in name:
        sim = "dual"
    elif "شريحة الكترونية" in name:
        sim = "esim"
    else:
        sim = "?"
    return {
        "model": name.split("،")[0].strip(),
        "storage": storage.group(1) if storage else None,
        "ram": ram.group(1) if ram else None,
        "sim": sim,
        "color": name.split(" - ")[-1].strip(),
    }


def collect(query, limit=8):
    offers = []
    for url in search(query, limit):
        try:
            r = fetch(url)
        except Exception as e:
            offers.append({
                "url": url, "source": None, "name": None, "price": None,
                "currency": None, "stock": None, "model": None, "storage": None,
                "ram": None, "sim": "?", "color": None, "error": str(e),
            })
            continue
        v = parse(r.get("name"))
        r.update(v)
        r["error"] = None
        offers.append(r)
    return offers
