"""Snapshot the latest offer row per URL into bench/traces/<store>/<hash>.json."""
import hashlib
import json
import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TRACES = os.path.join(HERE, "traces")


def slug(url):
    return hashlib.sha1(url.encode("utf-8")).hexdigest()[:10]


def main():
    c = sqlite3.connect(os.path.join(ROOT, "data", "shop.db"))
    c.row_factory = sqlite3.Row
    rows = c.execute("select * from offers order by fetched_at").fetchall()
    latest = {}
    for r in rows:
        latest[r["url"]] = dict(r)
    n = 0
    for url, row in sorted(latest.items()):
        d = os.path.join(TRACES, str(row["store"]))
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, slug(url) + ".json"), "w", encoding="utf-8") as f:
            json.dump(row, f, ensure_ascii=False, sort_keys=True, indent=1)
        n += 1
    print("recorded", n, "traces into", TRACES)


if __name__ == "__main__":
    main()
