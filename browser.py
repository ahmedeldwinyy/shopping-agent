import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page(locale="en-US")
    page.goto(url, timeout=60000, wait_until="domcontentloaded")
    print("title:", page.title())

    price = page.locator(".a-price-whole")
    if price.count():
        print("price:", price.first.inner_text())
    else:
        print("price: not found on this page")

    browser.close()
