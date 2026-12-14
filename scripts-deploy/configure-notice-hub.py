import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
parser = argparse.ArgumentParser()
parser.add_argument('action', choices=['prepare', 'model-test', 'launch', 'health'])
parser.add_argument('install_dir', type=Path)
args = parser.parse_args()
root = args.install_dir
config_path = root / '.env'
values = {}
for line in config_path.read_text(encoding='utf-8').splitlines():
    if '=' in line and not line.lstrip().startswith('#'):
        key, value = line.split('=', 1)
        values[key.strip()] = value.strip()
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

if args.action == 'prepare':
    archive = Path(__file__).parent / 'notice-hub-download-v1.1.0' / 'QQ-Notice-Hub.zip'
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != '8b73842504be6748d6a458c066b84cfc4da7d945363fce9bc48c3bed134cced8':
        raise SystemExit('Release checksum mismatch')
    for name in ('QQ-Notice-Hub.exe', 'noticehub.exe'):
        if not (root / name).is_file():
            raise SystemExit('Missing executable: ' + name)
    text = config_path.read_text(encoding='utf-8')
    for key in ('NOTICEHUB_WEB_TOKEN', 'NOTICEHUB_ONEBOT_TOKEN'):
        if not values.get(key):
            text = text.replace(key + '=\n', key + '=' + secrets.token_urlsafe(32) + '\n')
    config_path.write_text(text, encoding='utf-8')
    account = subprocess.check_output(['whoami'], text=True).strip()
    completed = subprocess.run(['icacls.exe', str(config_path), '/inheritance:r', '/grant:r', account + ':(F)', '*S-1-5-18:(F)'], capture_output=True)
    if completed.returncode:
        raise SystemExit('Could not restrict configuration permissions')
    print(json.dumps({'prepared': True, 'install_dir': str(root), 'archive_sha256': digest, 'service_executable': 'noticehub.exe'}))
elif args.action == 'model-test':
    payload = {'model': values['NOTICEHUB_LLM_MODEL'], 'messages': [{'role': 'user', 'content': 'Reply with exactly OK.'}], 'stream': False, 'max_tokens': 32}
    request = urllib.request.Request(values['NOTICEHUB_LLM_ENDPOINT'], data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + values['NOTICEHUB_LLM_API_KEY']})
    try:
        with opener.open(request, timeout=120) as response:
            result = json.load(response)
            content = result.get('choices', [{}])[0].get('message', {}).get('content', '')
            print(json.dumps({'http': response.status, 'model': result.get('model'), 'reply': content, 'usage': result.get('usage')}, ensure_ascii=False))
    except urllib.error.HTTPError as error:
        try:
            data = json.loads(error.read())
            message = str(data.get('error', {}).get('message', 'HTTP request failed'))
        except Exception:
            message = 'HTTP request failed'
        for key in ('NOTICEHUB_LLM_API_KEY', 'NOTICEHUB_WEB_TOKEN', 'NOTICEHUB_ONEBOT_TOKEN'):
            if values.get(key):
                message = message.replace(values[key], '[REDACTED]')
        print(json.dumps({'http': error.code, 'error': message[:400]}, ensure_ascii=False))
        sys.exit(1)
    except Exception as error:
        print(json.dumps({'error_type': type(error).__name__}))
        sys.exit(1)
elif args.action == 'launch':
    child = subprocess.Popen([str(root / 'QQ-Notice-Hub.exe'), '--no-browser'], cwd=str(Path(__file__).parent), creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
    print(json.dumps({'launcher_pid': child.pid}))
elif args.action == 'health':
    request = urllib.request.Request('http://127.0.0.1:8766/api/health', headers={'Authorization': 'Bearer ' + values['NOTICEHUB_WEB_TOKEN']})
    try:
        with opener.open(request, timeout=10) as response:
            data = json.load(response)
            print(json.dumps({'http': response.status, 'health': data}, ensure_ascii=False))
    except Exception as error:
        print(json.dumps({'error_type': type(error).__name__}))
        sys.exit(1)
