"""Same job as a live fetch, but reads a recorded trace. No network."""
import json
import os

from record import TRACES, slug


def load(store, url):
    path = os.path.join(TRACES, store, slug(url) + ".json")
    if not os.path.exists(path):
        raise KeyError("no trace for " + url)
    with open(path, encoding="utf-8") as f:
        return json.load(f)
