import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).parent / 'notice-hub-source'
python = root / '.venv' / 'Scripts' / 'python.exe'
env = os.environ.copy()
env['TEMP'] = env['TMP'] = str(root / 'nh-tmp')
env['PYTHONIOENCODING'] = 'utf-8'
command = [str(python), '-m', 'PyInstaller', '--noconfirm', '--clean',
           '--distpath', str(root / 'packaging' / 'dist'),
           '--workpath', str(root / 'packaging' / 'build'),
           str(root / 'packaging' / 'noticehub.spec')]
result = subprocess.run(command, cwd=root / 'packaging', env=env)
sys.exit(result.returncode)
