from pathlib import Path
import urllib.request
import urllib.error
import json
p=Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0\.env')
v=dict(s.split('=',1) for s in p.read_text(encoding='utf-8').splitlines() if '=' in s and not s.startswith('#'))
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
for path in ('/api/settings','/api/wechat/status','/api/health'):
    req=urllib.request.Request('http://127.0.0.1:8766'+path,headers={'X-Token':v['NOTICEHUB_WEB_TOKEN']})
    try:
        with opener.open(req,timeout=8) as r:
            print(path,r.status,r.read(300).decode('utf-8',errors='replace'))
    except urllib.error.HTTPError as e:
        location=e.headers.get('Location','')
        for value in v.values():
            if len(value)>20:location=location.replace(value,'[REDACTED]')
        print(path,'HTTP',e.code,'location',location)
    except Exception as e:print(path,type(e).__name__,str(e))
