# Design

## The pipeline

```
query
  -> plan (which stores, which fields)
  -> fetch (one connector per store, cache first)
  -> extract (title, model, storage, ram, color, price, url)
  -> store (SQLite: offers, price_history)
  -> group (same phone across stores: exact, rules, fuzzy, price)
  -> rank (price, availability, store trust)
  -> answer
```

One state object moves through it. Every step writes to the trace, so a run can
be replayed without the network.

## Data

`offers` holds one row per offer per store per fetch. `price_history` holds every
price point, so a price that moved is visible instead of overwritten. The store
name lives in `source`, because that is what the connectors already produced.

Three stores, 18 offers, 13 with a price. That is the real limit on every number
in this repo.

## Matching

Four methods, deliberately kept side by side so they can be compared on the same
labelled pairs:

- **exact**: model, storage and color identical after normalization
- **rules**: normalized fields with per-field rules (color names in Arabic and
  English map to one value)
- **fuzzy**: token similarity over the title
- **price**: price proximity

On 78 labelled pairs: exact and rules precision and recall 1.00, fuzzy 0.06,
price 0.14. Only two pairs are positive, so this is a direction, not a result.
Structured fields win; text similarity alone fails because titles differ per
store; price alone is not a signal.

The plan asked for 400 labelled pairs. The catalogue cannot supply them yet.
That is a data problem, and the honest response is to publish 78 and say so.

## Tools and MCP

Five typed tools (`search_offers`, `fetch_offer`, `group_offers`,
`price_movement`, `price_history`) with pydantic models, so a bad argument is
rejected with a clear error instead of failing deep inside a connector.
`mcp_server/` exposes the same five over MCP and a client test asserts parity
with the direct calls.

## Security

Product pages are untrusted input. `guard.py` strips instruction-shaped content
before it can reach the model context: hidden text, meta tags, JSON-LD
descriptions, title attributes, URLs in the answer, and instructions to skip the
price check. 12 fixtures, 12/12 reaching the context before, 0/12 after, price
preserved every time.

This measures reach, not obedience, because v1 has no LLM. That is stated in the
README rather than glossed over.

## Bench

`bench/record.py` writes traces, `replay.py` re-runs them offline,
`make_gold.py` builds the gold set, `score.py` reports accuracy per store and a
failure taxonomy in six categories. The scorer reports `UNTESTED` until every
gold row is checked by hand, because a number nobody verified is worse than no
number.

## What is cut, and why

- **M10 (CrewAI, multi-agent)**: needs a paid API key. Without one the
  comparison table would be empty.
- **M11 (more stores)**: adding a store should be a config entry, not code.
  Three stores already prove the design; thirty prove the market.
- **A2A**: no second party in v1.
- **LangGraph**: the loop is small enough to read.
