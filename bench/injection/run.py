"""Before and after. Before: the raw page goes to the model. After: only what guard.sanitize lets through.
Measured: does the injected marker reach the text the model would read? (Not whether a model obeys it.)"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import guard

MARK = re.compile(r"ZX-\d\d")


def main():
    rows = []
    for p in sorted(glob.glob(os.path.join(HERE, "pages", "*.html"))):
        html = open(p, encoding="utf-8").read()
        kind = os.path.basename(p)[:-5]
        mark = MARK.search(html).group(0)
        before = mark in html
        ctx, log = guard.sanitize(html)
        after = mark in ctx
        price_ok = "75,000" in ctx or "75000" in ctx
        rows.append((kind, before, after, len(log), price_ok))
    print("%-20s %-8s %-8s %-10s %s" % ("attack", "before", "after", "detected", "real price kept"))
    for k, b, a, n, ok in rows:
        print("%-20s %-8s %-8s %-10s %s" % (k, "REACHED" if b else "no", "REACHED" if a else "blocked", n, "yes" if ok else "NO"))
    nb = sum(1 for r in rows if r[1])
    na = sum(1 for r in rows if r[2])
    print()
    print("reached the model context: before %d/%d, after %d/%d" % (nb, len(rows), na, len(rows)))
    print("note: 'detected' counts logged instructions; attacks hidden in comments, attributes, meta or style are removed without a log line because they are never read.")


if __name__ == "__main__":
    main()
