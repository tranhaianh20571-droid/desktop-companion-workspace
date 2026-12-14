from pathlib import Path
import json
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
install = Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
values = dict(line.split('=', 1) for line in (install / '.env').read_text(encoding='utf-8').splitlines() if '=' in line and not line.startswith('#'))
request = urllib.request.Request('http://127.0.0.1:8766/api/napcat/qrcode', headers={'X-Token': values['NOTICEHUB_WEB_TOKEN']})
with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request, timeout=30) as response:
    raw = response.read(1024 * 1024)
if not raw.startswith(b'\x89PNG\r\n\x1a\n'):
    raise SystemExit('The QR endpoint did not return a PNG')
target = Path(__file__).parent / 'notice-hub-qq-login.png'
target.write_bytes(raw)
print(json.dumps({'png': str(target), 'bytes': len(raw)}, ensure_ascii=False))
