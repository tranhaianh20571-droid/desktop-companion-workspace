import datetime as dt
import hashlib
from pathlib import Path
import shutil
import socket

root = Path(__file__).parent
install = Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
build = root / 'notice-hub-source' / 'packaging' / 'dist' / 'noticehub'
if not all((build / name).exists() and (install / name).exists() for name in ('noticehub.exe', '_internal')):
    raise SystemExit('Build or installed runtime is missing')
with socket.socket() as connection:
    if connection.connect_ex(('127.0.0.1', 8766)) == 0:
        raise SystemExit('Service still running on 8766')
backup = install / ('backup-qq-fix-' + dt.datetime.now().strftime('%Y%m%d-%H%M%S'))
backup.mkdir()
for name in ('noticehub.exe', '_internal'):
    shutil.move(str(install / name), str(backup / name))
try:
    for name in ('noticehub.exe', '_internal'):
        source, target = build / name, install / name
        if source.is_dir():
            shutil.copytree(source, target)
        else:
            shutil.copy2(source, target)
    def inventory(folder):
        return {str(f.relative_to(folder)): hashlib.sha256(f.read_bytes()).hexdigest() for f in folder.rglob('*') if f.is_file()}
    if inventory(install / '_internal') != inventory(build / '_internal'):
        raise RuntimeError('Runtime inventory mismatch')
    actual_hash = hashlib.sha256((install / 'noticehub.exe').read_bytes()).hexdigest()
    if actual_hash != hashlib.sha256((build / 'noticehub.exe').read_bytes()).hexdigest():
        raise RuntimeError('Executable checksum mismatch')
except Exception:
    for name in ('noticehub.exe', '_internal'):
        target = install / name
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
        shutil.move(str(backup / name), str(target))
    raise
print('Deployed DingTalk redirect repair. SHA256:', actual_hash)
print('Previous build backup:', backup)
print('Original backup preserved:', (install / 'original-service-v1.1.0').is_dir())
