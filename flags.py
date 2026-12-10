def label(key):
    model, storage = key
    return (model or "unknown") + " " + (storage or "?") + "GB"


def flags(offer, cluster_prices):
    out = []
    if not offer:
        return ["price?"]
    price = offer.get("price")
    if not price:
        out.append("price?")
    stock = offer.get("stock")
    if not stock or "InStock" not in stock:
        out.append("stock?")
    if price and cluster_prices:
        mid = sorted(cluster_prices)[len(cluster_prices) // 2]
        if float(price) < mid * 0.5:
            out.append("installment?")
    return out


def conflict(offers):
    sims = set(o.get("sim") for o in offers if o.get("sim") and o.get("sim") != "?")
    rams = set(o.get("ram") for o in offers if o.get("ram"))
    return len(sims) > 1 or len(rams) > 1
