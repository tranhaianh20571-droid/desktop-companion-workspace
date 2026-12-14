import json, sys, urllib.request
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
install=Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
v=dict(l.split('=',1) for l in (install/'.env').read_text(encoding='utf-8').splitlines() if '=' in l and not l.startswith('#'))
token=v['NOTICEHUB_WEB_TOKEN']
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def call(path, body=None):
    data=json.dumps(body).encode() if body is not None else None
    req=urllib.request.Request('http://127.0.0.1:8766'+path,data=data,method='POST' if data else 'GET',headers={'X-Token':token,'Content-Type':'application/json'})
    with opener.open(req,timeout=60) as r: return json.load(r)
courses=call('/api/chaoxing/courses').get('courses') or []
ids=sorted({str(c['course_id']) for c in courses if c.get('course_id')})
print('course_ids=',len(ids))
res=call('/api/settings',{'chaoxing_group_whitelist':ids,'chaoxing_enabled':True})
print('ok=',res.get('ok'),'whitelist_count=',len(res.get('chaoxing_group_whitelist') or []))
print('verify=',call('/api/settings').get('chaoxing_group_whitelist'))
