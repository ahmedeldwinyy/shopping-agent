import csv, difflib, re, sqlite3

COLORS = {
    "black": "black", "اسود": "black", "أسود": "black",
    "blue": "blue", "ازرق": "blue", "أزرق": "blue", "داكن": "blue",
    "orange": "orange", "برتقالي": "orange", "برتقالى": "orange",
    "silver": "silver", "فضي": "silver", "فضى": "silver",
    "white": "white", "ابيض": "white", "أبيض": "white",
    "lavender": "lavender", "لافندر": "lavender",
    "gold": "gold", "ذهبي": "gold", "green": "green", "اخضر": "green", "أخضر": "green",
    "pink": "pink", "وردي": "pink", "gray": "gray", "grey": "gray", "رمادي": "gray",
}


def color_of(text):
    t = (text or "").lower()
    for k, v in COLORS.items():
        if k in t:
            return v
    return None


def load():
    c = sqlite3.connect("data/shop.db")
    c.row_factory = sqlite3.Row
    rows = c.execute(
        "select url, store, model, storage, ram, color, price "
        "from offers where price is not null group by url"
    ).fetchall()
    return {r["url"]: dict(r) for r in rows}


def m_exact(a, b):
    return (a["model"], a["storage"], color_of(a["color"])) == (b["model"], b["storage"], color_of(b["color"])) and color_of(a["color"]) is not None


def m_fuzzy(a, b):
    sa = " ".join(str(a[k]) for k in ("model", "storage", "color"))
    sb = " ".join(str(b[k]) for k in ("model", "storage", "color"))
    return difflib.SequenceMatcher(None, sa.lower(), sb.lower()).ratio() >= 0.85


def m_rules(a, b):
    if a["model"] != b["model"] or a["storage"] != b["storage"]:
        return False
    ca, cb = color_of(a["color"]), color_of(b["color"])
    return ca == cb and ca is not None


def m_price(a, b):
    if a["model"] != b["model"] or a["storage"] != b["storage"]:
        return False
    return abs(a["price"] - b["price"]) / max(a["price"], b["price"]) < 0.05


METHODS = {"exact": m_exact, "fuzzy": m_fuzzy, "rules": m_rules, "price": m_price}


def main():
    offers = load()
    labels = []
    for r in csv.reader(open("labels.csv", encoding="utf-8")):
        if r[0] in offers and r[1] in offers:
            labels.append((offers[r[0]], offers[r[1]], r[2] == "y"))
    pos = sum(1 for x in labels if x[2])
    print("labeled pairs:", len(labels), "| same:", pos, "| different:", len(labels) - pos)
    for name, fn in METHODS.items():
        tp = fp = fn_ = tn = 0
        for a, b, y in labels:
            p = fn(a, b)
            if p and y: tp += 1
            elif p and not y: fp += 1
            elif not p and y: fn_ += 1
            else: tn += 1
        prec = tp / (tp + fp) if tp + fp else None
        rec = tp / (tp + fn_) if tp + fn_ else None
        print(name, "| tp", tp, "fp", fp, "fn", fn_, "tn", tn, "| precision", prec, "| recall", rec)
    if pos < 10:
        print("WARNING: only", pos, "same pairs. Precision/recall are not reliable yet.")


main()
