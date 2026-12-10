"""Accuracy per store from recorded traces and the hand-checked gold file. No network."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from failures import CATEGORIES, classify
from record import HERE, TRACES
from replay import load


def main():
    path = os.path.join(HERE, "gold.csv")
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    stores = sorted({r["store"] for r in rows} | set(os.listdir(TRACES)))
    misses = {c: 0 for c in CATEGORIES}
    print("store      checked  right  accuracy")
    total_checked = total_right = 0
    for s in stores:
        mine = [r for r in rows if r["store"] == s]
        checked = [r for r in mine if r["checked"].strip().lower() == "yes"]
        if not checked:
            print("%-10s %7d  %5s  UNTESTED (%d rows, none hand-checked)" % (s, 0, "-", len(mine)))
            continue
        right = 0
        for r in checked:
            try:
                t = load(s, r["url"])
            except KeyError:
                t = None
            cat = classify(r, t)
            if cat is None:
                right += 1
            else:
                misses[cat] += 1
        total_checked += len(checked)
        total_right += right
        print("%-10s %7d  %5d  %.1f%%" % (s, len(checked), right, 100.0 * right / len(checked)))
    print()
    print("failure category   count")
    for c in CATEGORIES:
        print("%-17s %6d" % (c, misses[c]))
    print("misses:", sum(misses.values()), "| checked:", total_checked, "| right:", total_right)
    assert sum(misses.values()) + total_right == total_checked


if __name__ == "__main__":
    main()
