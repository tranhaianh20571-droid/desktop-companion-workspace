import sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(Path(__file__).parent / 'notice-hub-source'))
import shutil
import tempfile
from noticehub.receivers.browser_cookie import read_chaoxing_cookie

r = read_chaoxing_cookie()
print('ok=', r.get('ok'), 'source=', r.get('source'), 'category=', r.get('category'))
print('error=', r.get('error'), 'detail=', r.get('detail'))
for a in r.get('attempts', []):
    print('  attempt:', a.get('source'), a.get('category'), '|', a.get('error'), '|', a.get('detail'))

# 测试 Chrome Cookies 能否复制（不读取内容）
ck = Path(r'C:\Users\34292\AppData\Local\Google\Chrome\User Data\Default\Network\Cookies')
if ck.exists():
    try:
        with tempfile.TemporaryDirectory() as td:
            shutil.copy2(ck, Path(td) / 'Cookies')
        print('CHROME_COPY=OK')
    except Exception as e:
        print('CHROME_COPY=FAIL', type(e).__name__, str(e)[:200])
