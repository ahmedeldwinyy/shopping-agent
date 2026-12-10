def label(key):
    model, storage, ram, sim = key
    return " ".join(x for x in [
        model or "unknown",
        (storage or "?") + "GB",
        "ram " + (ram or "?"),
        sim or "?",
    ])


def flags(offer, cluster_prices):
    out = []
    if not offer:
        return ["price?"]
    price = offer.get("price")
    if not price:
        out.append("price?")
    if not offer.get("storage") or not offer.get("ram") or offer.get("sim") == "?":
        out.append("match?")
    stock = offer.get("stock")
    if not stock or "InStock" not in stock:
        out.append("stock?")
    if price and cluster_prices:
        mid = sorted(cluster_prices)[len(cluster_prices) // 2]
        if float(price) < mid * 0.5:
            out.append("installment?")
    return out
