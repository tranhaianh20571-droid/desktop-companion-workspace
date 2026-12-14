import json
import sys
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
install = Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
values = dict(
    line.split('=', 1)
    for line in (install / '.env').read_text(encoding='utf-8').splitlines()
    if '=' in line and not line.startswith('#')
)
token = values['NOTICEHUB_WEB_TOKEN']
cookie = Path(__file__).parent.joinpath('.chaoxing-cookie-tmp').read_text(encoding='utf-8').strip()
if not cookie:
    raise SystemExit('Empty cookie')
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def call(path, body=None):
    data = json.dumps(body).encode() if body is not None else (b'{}' if path.endswith('/validate') else None)
    req = urllib.request.Request(
        'http://127.0.0.1:8766' + path,
        data=data,
        method='POST' if body is not None or data is not None else 'GET',
        headers={'X-Token': token, 'Content-Type': 'application/json'},
    )
    with opener.open(req, timeout=60) as r:
        return r.status, json.load(r)

status, saved = call('/api/settings', {'chaoxing_cookie': cookie, 'chaoxing_enabled': True})
print('save_http=', status, 'ok=', saved.get('ok'), 'has_cookie=', (saved.get('chaoxing_cookie') or {}).get('has_cookie'))
if not saved.get('ok'):
    print('save_error=', str(saved.get('error'))[:200]); raise SystemExit(1)
status, val = call('/api/chaoxing/cookie/validate', {})
print('validate_http=', status, 'ok=', val.get('ok'), 'valid=', val.get('valid'), 'detail=', str(val.get('error') or val.get('detail') or '')[:200])
status, courses = call('/api/chaoxing/courses')
items = courses.get('courses') or courses.get('groups') or []
print('courses_http=', status, 'ok=', courses.get('ok'), 'course_count=', len(items))
for c in items[:8]:
    print('  course:', str(c.get('name') or c.get('title') or '')[:50])
