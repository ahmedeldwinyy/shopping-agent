import sys, re, httpx

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
url = sys.argv[1]

html = httpx.get(url, headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.9"}, follow_redirects=True, timeout=30).text

title = re.search(r'<meta[^>]+property="og:title"[^>]+content="([^"]+)"', html)
cur, amount = None, None

m = re.search(r'"priceCurrency"\s*:\s*"([A-Z]{3})"\s*,\s*"price"\s*:\s*([\d.]+)', html)
if m:
    cur, amount = m.group(1), m.group(2)
else:
    m2 = re.search(r'"final_price"\s*:\s*([\d.]+)', html)
    if m2:
        amount = m2.group(1)

stock = re.search(r'"availability"\s*:\s*"([^"]+)"', html)

print("name:    ", title.group(1) if title else None)
print("price:   ", amount)
print("currency:", cur)
print("stock:   ", stock.group(1) if stock else None)
