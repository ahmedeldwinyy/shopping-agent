# shopping-agent

An agent that searches Egyptian phone stores, groups the same phone across
stores, and keeps a price history. Built as a learning project, measured
honestly, with every number below reproducible offline.

## What it does

- Searches three stores: btech, jumia, amazon.eg
- Stores every offer in SQLite (`data/shop.db`) with a cache and a price
  history, so a price that moved is visible instead of overwritten
- Groups offers that are the same phone across stores (model + storage + color),
  using four matching methods so they can be compared
- Exposes five typed tools over MCP, with a parity test against the direct calls
- Guards against prompt injection hidden in product pages (12 fixtures)
- Scores accuracy offline from recorded traces, with a failure taxonomy

## Quickstart

```
pip install pydantic "mcp<2"

python find.py "iphone 17 pro"            # search the three stores
python match.py           # matching accuracy on the labelled pairs
python bench/score.py     # bench accuracy from recorded traces
```

Everything except the live search runs with no network and no API key.

## Accuracy

Matching, on 78 hand-labelled pairs from the current catalogue (2 same, 76 different):

| method | precision | recall | what it means |
|---|---|---|---|
| exact  | 1.00 | 1.00 | model + storage + color identical |
| rules  | 1.00 | 1.00 | normalized rules over the same fields |
| fuzzy  | 0.06 | -    | text similarity alone; false positives on titles |
| price  | 0.14 | -    | price proximity alone; false positives |

Read this as a direction, not a result. There are only two positive pairs in the
whole set, so precision on positives rests on a sample of two. The plan called
for 400 pairs; the catalogue has 18 offers, which is the real limit here. The
number that matters is the ordering: structured fields beat text similarity, and
price alone is not a signal.

Bench, from 18 recorded traces and 13 gold rows:

```
python bench/score.py
```

reports `UNTESTED` until every gold row is checked by hand. That is the honest
state, not a bug: the scorer refuses to report accuracy it cannot stand behind.

## Security

12 injection fixtures in `bench/injection/pages`, each one trying to make the
agent skip the price check, follow an outside URL, or read a hidden instruction.

```
python bench/injection/run.py
python -m pytest -q tests/test_guard.py
```

Before the guard: 12 of 12 reached the model context. After: 0 of 12, and the
real price survived every time.

This measures what reaches the model's context, not what the model obeys,
because v1 has no LLM in the loop. That distinction is the whole point of the
measurement.

## Limits

- Three stores only. Jumia is reported as blocked when it blocks; it is not
  worked around.
- 18 offers in the database, 13 with a price. Too small for statistics.
- `bench/gold.csv` is unchecked, so the bench score is UNTESTED.
- The multi-agent and CrewAI variants (M10) are not built: they need an LLM API
  key, and that costs money.
- More stores (M11) are not done. Adding one should be a config entry, not code.
- Traces are offer rows, not raw HTML, so a replay cannot re-parse a page.
- No demo recording yet.

## Layout

```
core.py shops.py find.py        search and the store connectors
store.py                        SQLite: offers, cache, price history
rank.py variants.py price.py    ranking, variant grouping, price movement
tools.py test_tools.py          five typed tools (pydantic) + tests
mcp_server/                     the same tools over MCP, with a parity test
label.py match.py labels.csv    labelling tool and four matching methods
bench/                          record, replay, gold, score, failure taxonomy
bench/injection/                12 injection pages and the before/after run
guard.py tests/                 the injection guard and its tests
```
