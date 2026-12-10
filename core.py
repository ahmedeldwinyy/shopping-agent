import re, time
from playwright.sync_api import sync_playwright
from shops import fetch

ALIASES = {
    "ابل": "apple", "ايفون": "iphone", "برو": "pro", "ماكس": "max",
    "سامسونج": "samsung", "جالاكسي": "galaxy", "شاومي": "xiaomi",
    "ريلمي": "realme", "اوبو": "oppo", "هواوي": "huawei",
    "جوجل": "google", "بيكسل": "pixel", "انفينكس": "infinix",
}
DROP = {"with", "face", "id", "gb", "ram", "tax", "paid", "buy", "online"}


def search_btech(query, limit=8):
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


def search_amazon(query, limit=4):
    with sync_playwright() as p:
        b = p.chromium.launch(headless=False)
        pg = b.new_page(locale="en-US")
        pg.goto("https://www.amazon.eg/s?k=" + query.replace(" ", "+"),
                timeout=60000, wait_until="domcontentloaded")
        time.sleep(4)
        cards = pg.locator("div[data-asin]")
        links = []
        for i in range(cards.count()):
            asin = cards.nth(i).get_attribute("data-asin")
            if asin and len(asin) == 10:
                u = "https://www.amazon.eg/dp/" + asin
                if u not in links:
                    links.append(u)
        b.close()
    return links[:limit]


def normalize(text):
    if not text:
        return None
    t = text.split("Buy Online")[0].lower()
    t = re.sub(r"\([^)]*\)", " ", t)
    t = re.sub(r"[^\w ]+", " ", t)
    words = [ALIASES.get(w, w) for w in t.split()]
    words = [w for w in words if w not in DROP]
    return " ".join(words).strip() or None


def parse(name):
    blank = {"model": None, "storage": None, "ram": None, "sim": "?", "color": None}
    if not name:
        return blank
    full = name.split("Buy Online")[0]
    storage = re.search(r"(\d+)\s*(?:GB|جيجا)", full)
    ram = re.search(r"رام\s*(\d+)", full) or re.search(r"(\d+)\s*GB\s*RAM", full, re.I)
    head = full.split("،")[0].split(",")[0].split(" - ")[0]
    head = re.sub(r"(\d+)\s*(?:GB|جيجا)", " ", head)
    head = re.sub(r"رام\s*\d+", " ", head)
    head = re.sub(r"\d+\s*GB\s*RAM", " ", head, flags=re.I)
    if "شريحتين" in name or "dual sim" in name.lower():
        sim = "dual"
    elif "شريحة الكترونية" in name or "esim" in name.lower() or "e-sim" in name.lower():
        sim = "esim"
    else:
        sim = "?"
    return {
        "model": normalize(head),
        "storage": storage.group(1) if storage else None,
        "ram": ram.group(1) if ram else None,
        "sim": sim,
        "color": name.split(" - ")[-1].strip() if " - " in name else None,
    }


def collect(query, btech=8, amazon=4):
    offers = []
    urls = search_btech(query, btech) + search_amazon(query, amazon)
    for url in urls:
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
