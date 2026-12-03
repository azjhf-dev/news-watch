# news-watch
RSS news watch poller + dashboard. Stdlib Python. Env: POLL_MINUTES (default 2), INGEST_TOKEN, PORT.

## Inference triage (/inference)
Items are sorted into domains (LocalLLaMA, harnesses, CUDA, ROCm, V100) and tagged with an action
(read, repo to fork, debunk, test, engine re-iteration). All rules are in `triage_rules.py`
(or a JSON file via `TRIAGE_RULES_JSON`). Pages: `/inference` (filter chips), `/inference.csv`,
`/api/inference.json`. Extra public feeds (GitHub release atoms, HN search) are listed in
`triage_rules.EXTRA_FEEDS` with their own poll intervals. Reddit is not polled here: the logged-out
browser job posts items to `POST /api/ingest` with `"topics": ["inference"]`, same 10 min cadence
and rate-limit rules as before. Rules are keyword heuristics, so expect some misses and some noise.

The Reddit sub list and cadence for the browser ingest job are `REDDIT_SUBS` / `REDDIT_POLL_MINUTES` in `triage_rules.py`, served at `/api/inference-config`.
