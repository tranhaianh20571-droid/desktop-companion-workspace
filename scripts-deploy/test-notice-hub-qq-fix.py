import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).parent / 'notice-hub-source'
python = root / '.venv' / 'Scripts' / 'python.exe'
tmp = root / 'nh-tmp'
tmp.mkdir(exist_ok=True)
env = os.environ.copy()
env['TEMP'] = env['TMP'] = str(tmp)
env['PYTHONIOENCODING'] = 'utf-8'
modules = ['tests.test_napcat_admin', 'tests.test_napcat_admin_safety', 'tests.test_wechat_receiver', 'tests.test_wechat_probe', 'tests.test_wechat_integration', 'tests.test_wiki']
for round_number in (1, 2):
    result = subprocess.run([str(python), '-X', 'utf8', '-m', 'unittest', *modules], cwd=root, env=env)
    print(f'ROUND {round_number} EXIT {result.returncode}', flush=True)
    if result.returncode:
        sys.exit(result.returncode)
