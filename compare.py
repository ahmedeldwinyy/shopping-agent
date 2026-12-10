from shops import fetch

urls = [line.strip() for line in open("urls.txt") if line.strip()]
rows = [fetch(u) for u in urls]
rows = [r for r in rows if r.get("price")]
rows.sort(key=lambda r: float(r["price"]))

print("cheapest first")
for r in rows:
    print(r["price"].rjust(9), r["currency"], r["source"].ljust(8), r["name"][:55])
