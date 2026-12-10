import csv, io
from flags import label


def price_of(row):
    b = row["best"]
    return str(int(float(b["price"]))) if b else "?"


def url_of(row):
    b = row["best"]
    return (b or {}).get("url") or ""


def as_table(rows):
    body = []
    for i, r in enumerate(rows, 1):
        body.append([str(i), price_of(r), label(r["key"]),
                     ",".join(r["flags"]) or "ok", url_of(r)])
    if not body:
        return "nothing to show"
    widths = [max(len(row[c]) for row in body) for c in range(5)]
    out = []
    for row in body:
        out.append("  ".join(row[c].ljust(widths[c]) for c in range(5)).rstrip())
    return "\n".join(out)


def as_markdown(rows):
    out = ["| # | price | variant | store | flags | link |", "|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        b = r["best"]
        out.append("| " + str(i) + " | " + price_of(r) + " | " + label(r["key"]) +
                   " | " + ((b or {}).get("source") or "?") +
                   " | " + (",".join(r["flags"]) or "ok") + " | " + url_of(r) + " |")
    return "\n".join(out) + "\n"


def as_csv(rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["rank", "price", "currency", "variant", "store", "flags", "url", "listings", "unpriced"])
    for i, r in enumerate(rows, 1):
        b = r["best"]
        w.writerow([i, price_of(r), (b or {}).get("currency") or "", label(r["key"]),
                    (b or {}).get("source") or "", ",".join(r["flags"]), url_of(r),
                    r["count"], len(r["unpriced"])])
    return buf.getvalue()
