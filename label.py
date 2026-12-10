import csv, os, random, sqlite3, sys

OUT = "labels.csv"


def load():
    c = sqlite3.connect("data/shop.db")
    c.row_factory = sqlite3.Row
    rows = c.execute(
        "select url, store, model, storage, ram, sim, color, price "
        "from offers where price is not null group by url"
    ).fetchall()
    return [dict(r) for r in rows]


def show(tag, o):
    print(tag, o["store"], "|", o["model"], "|", o["storage"], "GB | ram", o["ram"],
          "|", o["sim"], "|", o["color"], "|", int(o["price"]))
    print("   ", o["url"][:90])


def main():
    offers = load()
    done = set()
    if os.path.exists(OUT):
        for r in csv.reader(open(OUT, encoding="utf-8")):
            done.add((r[0], r[1]))
    pairs = []
    auto = []
    for i in range(len(offers)):
        for j in range(i + 1, len(offers)):
            a, b = offers[i], offers[j]
            if (a["url"], b["url"]) in done:
                continue
            if a["model"] != b["model"] or a["storage"] != b["storage"]:
                auto.append((a["url"], b["url"], "n"))
                continue
            pairs.append((a, b))
    print("auto n:", len(auto))
    random.seed(1)
    random.shuffle(pairs)
    print("pairs left:", len(pairs), "| y = same phone, n = different, q = quit")
    f = open(OUT, "a", newline="", encoding="utf-8")
    w = csv.writer(f)
    for t in auto:
        w.writerow(t)
    f.flush()
    for k, (a, b) in enumerate(pairs, 1):
        print()
        print("#" + str(k))
        show("A", a)
        show("B", b)
        ans = ""
        while ans not in ("y", "n", "q"):
            ans = input("same? y/n/q: ").strip().lower()
        if ans == "q":
            break
        w.writerow([a["url"], b["url"], ans])
        f.flush()
    f.close()
    n = sum(1 for _ in open(OUT, encoding="utf-8"))
    print("labeled so far:", n)


if len(sys.argv) > 0 and __file__.endswith("label.py"):
    main()
