from pathlib import Path
import json
import urllib.request

install = Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
values = dict(line.split('=',1) for line in (install/'.env').read_text(encoding='utf-8').splitlines() if '=' in line and not line.startswith('#'))
token=values.get('NOTICEHUB_NAPCAT_API_TOKEN') or values['NOTICEHUB_ONEBOT_TOKEN']
request=urllib.request.Request('http://127.0.0.1:3001/get_login_info',data=b'{}',headers={'Content-Type':'application/json','Authorization':'Bearer '+token})
with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request,timeout=10) as response:
    data=json.load(response)
print(json.dumps({'http':response.status,'status':data.get('status'),'retcode':data.get('retcode'),'logged_in':bool((data.get('data') or {}).get('user_id'))}))
