import os
from pathlib import Path
import subprocess

install = Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
framework = install / 'desktop-qq-framework'
env = os.environ.copy()
env['NAPCAT_MAIN_PATH'] = str(framework / 'nativeLoader.cjs').replace('\\', '/')
env['NAPCAT_WORKDIR'] = str(framework)
env['NAPCAT_DEBUG_CONSOLE'] = '1'
log = (install / 'logs' / 'desktop-qq-launch.log').open('ab')
child = subprocess.Popen([str(framework / 'napimain.exe'), r'D:\QQ.exe', str(framework / 'napiloader.dll'), env['NAPCAT_MAIN_PATH']], cwd=install, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=log, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
print('Desktop Framework launcher pid:', child.pid)
