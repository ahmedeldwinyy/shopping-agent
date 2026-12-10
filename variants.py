import sys, time, re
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
        links = []
        for i in range(loc.count()):
            h = loc.nth(i).get_attribute("href")
            if h:
                links.append("https://btech.com" + h if h.startswith("/") else h)
        b.close()
    return links


def parse(name):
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
        "storage": storage.group(1) if storage else "?",
        "ram": ram.group(1) if ram else "?",
        "sim": sim,
        "color": name.split(" - ")[-1].strip(),
    }


query = sys.argv[1]
rows = []
for u in searchBtech(query)[:8]:
    try:
        r = fetch(u)
        if not r.get("price"):
            continue
        v = parse(r["name"])
        v["price"] = float(r["price"])
        v["url"] = u
        rows.append(v)
    except Exception as e:
        print("skip", type(e)._name_)

groups = {}
for r in rows:
    k = (r["model"], r["storage"], r["ram"], r["sim"])
    groups.setdefault(k, []).append(r)

print("cheapest per variant for:", query)
for k, rs in groups.items():
    best = min(rs, key=lambda x: x["price"])
    print(int(best["price"]), "EGP", k[0], k[1] + "GB", "ram " + k[2], k[3],
          "| colors:", len(rs), "|", best["color"])
