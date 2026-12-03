#!/bin/bash
# Reads sub list from /api/inference-config (falls back to a built-in list).
# Logged-out, one page per sub with jitter; stops nothing itself, caller must pause on errors.
# usage: cycle.sh LEASE ; browses subs logged-out, writes /tmp/inf-items.json, status to /tmp/inf-status.txt
L=$1
SUBS=$(tools web_fetch --url https://ash-news-watch.onrender.com/api/inference-config --json 2>/dev/null | python3 -c "
import sys,json,re
try:
    d=json.load(sys.stdin); t=d[0].get('content') or d[0].get('markdown') or ''
    print(' '.join(json.loads(re.search(r'\{.*\}',t,re.S).group(0))['reddit_subs']))
except Exception: pass")
[ -n "$SUBS" ] || SUBS="LocalLLaMA LocalLLM ROCm LocalAIServers vllm CUDA"
echo "subs: $SUBS" >&2
JS='const p=[...document.querySelectorAll("shreddit-post")].slice(0,25).map(e=>({title:e.getAttribute("post-title"),link:"https://www.reddit.com"+e.getAttribute("permalink"),published:e.getAttribute("created-timestamp")}));return {u:location.href,t:document.title,p:p}'
echo '[]' > /tmp/inf-items.json; : > /tmp/inf-status.txt
for s in $SUBS; do
  tools cloud_browser navigate --lease-id $L --tab-id 1 --url "https://www.reddit.com/r/$s/new/" --wait-until load >/dev/null 2>&1
  sleep 5
  tools cloud_browser execute-js --lease-id $L --tab-id 1 --script "$JS" --json > /tmp/inf-$s.json 2>/dev/null
  python3 - "$s" <<'PY'
import json,sys
s=sys.argv[1]
try:
    raw=json.load(open('/tmp/inf-%s.json'%s))
    x=raw.get('content',raw) if isinstance(raw,dict) else raw
    if isinstance(x,str): x=json.loads(x)
    p=x['p']
except Exception as e:
    open('/tmp/inf-status.txt','a').write('%s: ERROR %s\n'%(s,e)); sys.exit()
items=json.load(open('/tmp/inf-items.json'))
for i in p:
    if i.get('title') and i.get('link'):
        items.append({'title':i['title'],'link':i['link'],'published':i.get('published'),'source':'r/'+s,'topics':['inference']})
json.dump(items,open('/tmp/inf-items.json','w'))
open('/tmp/inf-status.txt','a').write('%s: %d posts (title=%s)\n'%(s,len(p),x.get('t','')[:40]))
PY
  sleep $((15 + RANDOM % 20))
done
cat /tmp/inf-status.txt
