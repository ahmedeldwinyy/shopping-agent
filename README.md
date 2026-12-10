# shopping-agent

An agent that reads product prices from Egyptian online stores and ranks the offers, so the answer is the cheapest verified price for a specific variant, not a guess.

## What it does today

- find.py: searches B.TECH for a query, opens the first results, reads each price, prints them cheapest first.
- variants.py: same, but parses model, storage, RAM and SIM type out of the Arabic product name, then prints the cheapest price per variant.
- shops.py: one connector per store, all returning the same fields: name, price, currency, stock, url, source.

## Verified on 10 December 2026

- B.TECH product pages: readable with plain HTTP. The price sits in an embedded JSON payload, not in a ld+json script tag.
- B.TECH search: JavaScript rendered. The raw HTML of /ar/s?q=... is 396 KB with zero product links, so search needs a real browser.
- Amazon.eg product pages: plain HTTP gets a 4 KB stub, a real browser gets the page. Browser required.
- B.TECH returns relative product links, so the domain has to be prepended.

## Run

    python shops.py URL
    python find.py "iphone 17"
    python variants.py "iphone 17"

## Known limits

- One store so far, so no cross-store comparison yet.
- Variant parsing is regex on Arabic names, so it will miss formats it has not seen.
- The browser window is visible and the waits are fixed sleeps.

## Next

- Add a second store and compare the same variant across both.
- Replace fixed sleeps with waits on real elements.
