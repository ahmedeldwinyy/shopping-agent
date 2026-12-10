"""Six ways a row can be wrong. Each miss gets exactly one."""
CATEGORIES = ["no_trace", "blocked", "price_missing", "price_wrong", "spec_wrong", "color_wrong"]


def same(a, b):
    return str(a).strip().lower() == str(b).strip().lower()


def classify(gold, trace):
    """Return None if the row is right, otherwise one category name."""
    if trace is None:
        return "no_trace"
    if trace.get("error"):
        return "blocked"
    if trace.get("price") is None:
        return "price_missing"
    if abs(float(trace["price"]) - float(gold["price"])) > 0.5:
        return "price_wrong"
    if not same(trace.get("model"), gold["model"]) or not same(trace.get("storage"), gold["storage"]):
        return "spec_wrong"
    if not same(trace.get("color"), gold["color"]):
        return "color_wrong"
    return None
