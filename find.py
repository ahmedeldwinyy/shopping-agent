import sys, time
from playwright.sync_api import sync_playwright
from shops import fetch


def searchBtech(query):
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
        n = loc.count()
        links = []
        for i in range(n):
            h = loc.nth(i).get_attribute("href")
            if h and h not in links:
                links.append("https://btech.com" + h if h.startswith("/") else h)
        b.close()
    return links


query = sys.argv[1]
urls = searchBtech(query)[:6]
print(chr(85)+chr(82)+chr(76)+chr(83), urls)
rows = []
for u in urls:
    try:
        r = fetch(u)
        if r.get("price"):
            rows.append(r)
    except Exception as e:
        print("skip", u)

rows.sort(key=lambda r: float(r["price"]))
print("cheapest first for:", query)
for r in rows:
    print(r["price"].rjust(9), r["currency"], r["source"].ljust(8), r["name"][:50])
