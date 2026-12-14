from pathlib import Path
import subprocess
import urllib.parse

root = Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
values = dict(
    line.split('=', 1)
    for line in (root / '.env').read_text(encoding='utf-8').splitlines()
    if '=' in line and not line.startswith('#')
)
token = values['NOTICEHUB_WEB_TOKEN']
url = 'http://127.0.0.1:8766/?token=' + urllib.parse.quote(token, safe='')
subprocess.Popen(['rundll32', 'url.dll,FileProtocolHandler', url], close_fds=True)
print('已用当前安装的有效令牌重新打开控制台页面（令牌内容不显示）')
