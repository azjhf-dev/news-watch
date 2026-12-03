# Reddit inference ingest (agent-side)
Reddit blocks datacenter IPs, so this runs from a real cloud browser, logged out, not from the Render service.
Every 10 min: acquire a browser lease (no saved profile), run `reddit_cycle.sh <lease_id>` (reads the sub list from
`/api/inference-config`, one page per sub, 15-35 s jitter), then POST the result to `/api/ingest` as
`{"items":[{title,link,published,source:"r/<sub>",topics:["inference"]}]}` with header `X-Token: $INGEST_TOKEN`.
The server dedups by link. On any block, captcha, empty read or error: stop, pause an hour, never bypass.
