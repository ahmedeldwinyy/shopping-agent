import sys, time
from playwright.sync_api import sync_playwright

q = sys.argv[1] if len(sys.argv) > 1 else "iphone 17"
u = "https://www.jumia.com.eg/catalog/?q=" + q.replace(" ", "+")

with sync_playwright() as p:
    b = p.chromium.launch(headless=False)
    pg = b.new_page(locale="ar-EG")
    r = pg.goto(u, timeout=60000, wait_until="domcontentloaded")
    time.sleep(6)
    hrefs = pg.eval_on_selector_all("a", "els => els.map(e => e.getAttribute('href') || '')")
    links = []
    for h in hrefs:
        if h.endswith(".html") and h not in links:
            links.append(h)
    print("status", r.status if r else "?", "links", len(links))
    for h in links[:5]:
        print(h)
    b.close()
