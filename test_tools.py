import json
import tools

o = tools.search_offers("iphone 17", use_cache=True)
print("search:", len(o.offers), "offers, cache:", o.from_cache)
print(o.offers[0].model_dump_json())
print("history rows:", len(tools.price_history("apple iphone 17 pro", 256).rows))
try:
    tools.fetch_offer(123)
except Exception as e:
    print("bad input rejected:", type(e).__name__)
print("tools:", [t.__name__ for t in tools.TOOLS])
