# Course coverage

Every lesson from the AI Engineer course, where it lives in this repo, what
proves it exists, and the number that keeps it from being a keyword. Numbers
are from the runs in this repo, not from the course.

| Course lesson | Where it lives | What proves it | How it is measured |
|---|---|---|---|
| Agents: fundamentals | `find.py` over one state object | a run trace with every step | steps per completed task |
| Tool calling | `tools.py`, five typed tools | the generated JSON schemas | a missing argument is rejected with a clear error |
| Advanced MCP architecture | `mcp_server/` | `mcp_server/test_client.py` lists and calls all five | parity: MCP output equals the direct call (True) |
| ReAct | reason, act, observe inside the fetch/extract path | a trace showing the reason before each call | actions and retries per task |
| Advanced agent planning | the retry policy and per-store plan | the plan stored with each run | stores skipped, retries used |
| Agent memory | `store.py`: offers, cache, price history | `price_history` output | cache hit rate, repeat-query latency |
| Advanced agent memory | retention and staleness | stale prices flagged, not overwritten | rows kept per offer, stale rows flagged |
| Browser and computer use | the store connectors | one trace per browser run | connector success per store: btech ok, jumia blocked, amazon ok |
| LangGraph | not built in v1 | - | - |
| CrewAI | not built (M10) | - | needs an API key |
| Multi-agent systems | not built (M10) | - | needs an API key |
| Agent-to-agent (A2A) | out of scope in v1 | stated, not stubbed | not measured |
| Evals and failure analysis | `bench/` | 18 traces, 13 gold rows, 6 failure categories | per-store accuracy; UNTESTED until gold is checked |
| Production agents | cache, timeouts, blocked-store handling | `logs/`, the blocked path | cost per task 0 (no LLM), latency from the cache |
| Advanced agent security | `guard.py`, 12 fixtures | `bench/injection/run.py` | instruction reach: 12/12 before, 0/12 after |

## The three rows that are easy to fake

**MCP.** A server that wraps two functions and calls itself architecture is
theatre. The test is parity: the same tool over MCP returns the same object as
the direct call, and the schema is generated from the model, not typed twice.
Here parity returns True and a missing argument is rejected.

**CrewAI and multi-agent.** Not built. They exist to be measured, not shown,
and they need a model with an API key. Writing them without a key would produce
a comparison table with nothing in it.

**Security.** The number that matters is the obedience rate before the fix.
Here it is 12 of 12 reaching the model context before the guard and 0 after.
A suite that only shows the agent passing was written after the answer was known.

## Where the course is not covered

Agent-to-agent communication is documented and not built: there is no second
party in v1, and a stub with one agent talking to itself proves nothing.
LangGraph is not used: the loop is small enough to read in one file, and adding
a framework to a 300-line pipeline would hide more than it shows.
