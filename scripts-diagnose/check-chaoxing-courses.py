import json, sys, urllib.request
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
install=Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
v=dict(l.split('=',1) for l in (install/'.env').read_text(encoding='utf-8').splitlines() if '=' in l and not l.startswith('#'))
req=urllib.request.Request('http://127.0.0.1:8766/api/chaoxing/courses',headers={'X-Token':v['NOTICEHUB_WEB_TOKEN']})
with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=60) as r: d=json.load(r)
items=d.get('courses') or []
print('top_keys=', list(d.keys()), 'count=', len(items))
if items: print('first_item_keys=', list(items[0].keys()) if isinstance(items[0],dict) else type(items[0]).__name__)
for c in items[:6]:
    if isinstance(c,dict): print('  ', {k:str(c[k])[:40] for k in list(c.keys())[:6]})
print('status=', json.dumps(d.get('chaoxing_status') or d.get('status') or {}, ensure_ascii=False)[:200])
