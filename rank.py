import sys
from core import collect
import store
from flags import flags, label, conflict


def cluster(offers):
    groups = {}
    for o in offers:
        key = (o.get("model"), o.get("storage"))
        groups.setdefault(key, []).append(o)
    return groups


def rank(groups):
    rows = []
    for key, offers in groups.items():
        priced = [o for o in offers if o.get("price")]
        prices = [float(o["price"]) for o in priced]
        best = min(priced, key=lambda o: float(o["price"])) if priced else None
        marks = flags(best, prices)
        if conflict(offers) and "match?" not in marks:
            marks.append("match?")
        rows.append({
            "key": key,
            "best": best,
            "count": len(offers),
            "unpriced": [o for o in offers if not o.get("price")],
            "flags": marks,
        })
    rows.sort(key=lambda r: float(r["best"]["price"]) if r["best"] else 9e12)
    return rows


def main(query, out=None, use_cache=False):
    offers = None
    if use_cache:
        offers = store.cached(query)
        if offers:
            print("from cache:", len(offers), "offers")
    if not offers:
        offers = collect(query)
    tokens = [w for w in query.lower().split() if len(w) > 2]
    usable = [o for o in offers if o.get("model") or o.get("price")]
    if tokens:
        usable = [o for o in usable if any(t in (o.get("model") or "") for t in tokens)]
    broken = [o for o in offers if o not in usable]
    by_store = {}
    for o in broken:
        by_store.setdefault(o.get("source") or "unknown", []).append(
            o.get("error") or "no data")
    saved = store.save(offers, query=query)
    rows = rank(cluster(usable))
    print("query:", query)
    print("fetched:", len(offers), "| priced:", len([o for o in offers if o.get("price")]),
          "| saved:", saved)
    print("")
    for i, r in enumerate(rows, 1):
        b = r["best"]
        marks = ",".join(r["flags"]) or "none"
        if b:
            print(str(i) + ".", int(float(b["price"])), b.get("currency") or "EGP",
                  "|", label(r["key"]), "|", b.get("source") or "?", "| flags:", marks)
            print("   ", b["url"])
            moved = store.movement(b["url"])
            if moved:
                print("    moved:", moved[0], "->", moved[1], "over", moved[2], "checks")
        else:
            print(str(i) + ".", "no price", "|", label(r["key"]), "| flags:", marks)
        if r["count"] > 1:
            print("    listings:", r["count"], "| unpriced:", len(r["unpriced"]))
    if not rows:
        print("nothing came back. every store failed, which is a result too.")
    if by_store:
        print("")
        print("not usable:", len(broken))
        for src, errs in by_store.items():
            print("   ", src, len(errs), "->", errs[0])
    if out:
        from render import as_markdown, as_csv
        text = as_csv(rows) if out.endswith(".csv") else as_markdown(rows)
        if by_store and not out.endswith(".csv"):
            text = text + "\nNot usable:\n"
            for src, errs in by_store.items():
                text = text + "- " + src + ": " + str(len(errs)) + " (" + errs[0] + ")\n"
        open(out, "w").write(text)
        print("")
        print("written:", out)
    return rows


if "pytest" not in sys.argv[0] and len(sys.argv) > 1:
    args = sys.argv[1:]
    out = args[args.index("--out") + 1] if "--out" in args else None
    main(args[0], out, "--cached" in args)
