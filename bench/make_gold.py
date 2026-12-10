"""Write gold.csv from the traces, once. Every row starts unchecked.
You open the product page, fix the expected values if they are wrong, and set checked to yes."""
import csv
import glob
import json
import os

from record import HERE, TRACES

OUT = os.path.join(HERE, "gold.csv")
FIELDS = ["url", "store", "model", "storage", "color", "price", "checked"]


def main():
    if os.path.exists(OUT):
        print("gold.csv already exists, not touching it")
        return
    rows = []
    for p in sorted(glob.glob(os.path.join(TRACES, "*", "*.json"))):
        t = json.load(open(p, encoding="utf-8"))
        if t.get("price") is None:
            continue
        rows.append([t["url"], t["store"], t["model"], t["storage"], t["color"], t["price"], "no"])
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        w.writerows(rows)
    print("wrote", len(rows), "rows to gold.csv, all unchecked")


if __name__ == "__main__":
    main()
