"""The five shopping tools. One typed interface, used by the CLI today and MCP later."""
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, validate_call

import core
import rank as rank_mod
import shops
import store


class Offer(BaseModel):
    model_config = ConfigDict(extra="allow")
    url: Optional[str] = None
    store: Optional[str] = None
    model: Optional[str] = None
    storage: Optional[Any] = None
    ram: Optional[Any] = None
    sim: Optional[str] = None
    color: Optional[str] = None
    price: Optional[float] = None
    error: Optional[str] = None


class OfferList(BaseModel):
    query: str
    from_cache: bool
    offers: list[Offer]


class Groups(BaseModel):
    query: str
    groups: list[list[Offer]]


class Rows(BaseModel):
    rows: list[Any]


def as_row(x):
    if isinstance(x, dict):
        return x
    if hasattr(x, "keys"):
        return dict(x)
    return list(x)


def as_offer(o):
    if isinstance(o, Offer):
        return o
    d = dict(o)
    if not d.get("store") and d.get("source"):
        d["store"] = d["source"]
    return Offer(**d)


@validate_call
def search_offers(query: str, use_cache: bool = True) -> OfferList:
    """Search all stores for a phone and return every offer found."""
    if use_cache:
        hit = store.cached(query)
        if hit:
            return OfferList(query=query, from_cache=True, offers=[as_offer(o) for o in hit])
    offers = core.collect(query)
    store.save(offers, query=query)
    return OfferList(query=query, from_cache=False, offers=[as_offer(o) for o in offers])


@validate_call
def fetch_offer(url: str) -> Offer:
    """Open one product page and read its current price."""
    return as_offer(shops.fetch(url))


@validate_call
def group_offers(query: str) -> Groups:
    """Group offers that are the same phone across stores."""
    found = search_offers(query)
    raw = rank_mod.cluster([o.model_dump() for o in found.offers])
    groups = []
    for g in raw:
        items = g if isinstance(g, (list, tuple)) else g.get("offers", [])
        groups.append([as_offer(o) for o in items])
    return Groups(query=query, groups=groups)


@validate_call
def price_movement(url: str) -> Rows:
    """How the price of one URL changed between observations."""
    r = store.movement(url)
    return Rows(rows=[as_row(x) for x in (r or [])])


@validate_call
def price_history(model: str, storage: Optional[int] = None) -> Rows:
    """Every price we saw for a model, oldest first."""
    r = store.history(model, storage)
    return Rows(rows=[as_row(x) for x in (r or [])])


TOOLS = [search_offers, fetch_offer, group_offers, price_movement, price_history]
