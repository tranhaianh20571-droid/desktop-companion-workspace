import argparse
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request
sys.stdout.reconfigure(encoding='utf-8')
p=argparse.ArgumentParser()
p.add_argument('path')
p.add_argument('--method',default='GET')
p.add_argument('--body')
p.add_argument('--timeout',type=int,default=20)
p.add_argument('--fields')
a=p.parse_args()
root=Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
v=dict(s.split('=',1) for s in (root/'.env').read_text(encoding='utf-8').splitlines() if '=' in s and not s.startswith('#'))
req=urllib.request.Request('http://127.0.0.1:8766'+a.path,method=a.method,data=a.body.encode() if a.body else None,headers={'X-Token':v['NOTICEHUB_WEB_TOKEN'],'Content-Type':'application/json'})
try:
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=a.timeout) as response:
        data=json.load(response)
        if a.fields:
            data={k:data.get(k) for k in a.fields.split(',')}
        result=json.dumps(data,ensure_ascii=False)
        for key in ('NOTICEHUB_LLM_API_KEY','NOTICEHUB_WEB_TOKEN','NOTICEHUB_ONEBOT_TOKEN','NOTICEHUB_WECHAT_KEY'):
            if v.get(key):result=result.replace(v[key],'[REDACTED]')
        print(result)
except urllib.error.HTTPError as e:
    print(json.dumps({'http':e.code,'error':e.reason},ensure_ascii=False));sys.exit(1)
except Exception as e:
    print(json.dumps({'error_type':type(e).__name__, 'reason':str(getattr(e,'reason',''))[:200]},ensure_ascii=False));sys.exit(1)
