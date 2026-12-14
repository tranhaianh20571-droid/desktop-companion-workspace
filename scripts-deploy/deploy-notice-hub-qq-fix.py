import datetime as dt
import hashlib
from pathlib import Path
import shutil
import socket

root = Path(__file__).parent
install = Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
build = root / 'notice-hub-source' / 'packaging' / 'dist' / 'noticehub'
backup = install / ('backup-wechat-fix-' + dt.datetime.now().strftime('%Y%m%d-%H%M%S'))
if not all((build / name).exists() and (install / name).exists() for name in ('noticehub.exe', '_internal')):
    raise SystemExit('Build or installed runtime is missing')
with socket.socket() as connection:
    if connection.connect_ex(('127.0.0.1', 8766)) == 0:
        raise SystemExit('Service still running')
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
        return {str(file.relative_to(folder)): hashlib.sha256(file.read_bytes()).hexdigest() for file in folder.rglob('*') if file.is_file()}
    actual = inventory(install / '_internal')
    expected = inventory(build / '_internal')
    if actual != expected:
        raise RuntimeError('Runtime inventory checksum mismatch')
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
print('Deployed QQ discovery repair; executable SHA256:', actual_hash)
print('Runtime files verified:', len(actual))
print('Previous repaired service backup:', backup)
print('Original service backup preserved:', (install / 'original-service-v1.1.0').is_dir())
