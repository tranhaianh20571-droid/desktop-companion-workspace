import hashlib
from pathlib import Path
import shutil
import socket
import sys

root = Path(__file__).parent
install = Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
build = root / 'notice-hub-source' / 'packaging' / 'dist' / 'noticehub'
backup = install / 'original-service-v1.1.0'
if not (build / 'noticehub.exe').is_file():
    raise SystemExit('Built service missing')
with socket.socket() as connection:
    if connection.connect_ex(('127.0.0.1', 8766)) == 0:
        raise SystemExit('Service is running; stop this installation before deployment')
if backup.exists():
    raise SystemExit('Backup already exists; refusing to overwrite')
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
    source_hash = hashlib.sha256((build / 'noticehub.exe').read_bytes()).hexdigest()
    actual_hash = hashlib.sha256((install / 'noticehub.exe').read_bytes()).hexdigest()
    if source_hash != actual_hash:
        raise RuntimeError('Deployed executable checksum mismatch')
except Exception:
    for name in ('noticehub.exe', '_internal'):
        target = install / name
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
        shutil.move(str(backup / name), str(target))
    raise
config = install / '.env'
text = config.read_text(encoding='utf-8')
if 'NOTICEHUB_PATCH_AUTO=' not in text:
    with config.open('a', encoding='utf-8') as output:
        output.write('\n# Preserve the local WeChat fix until an upstream version includes it.\nNOTICEHUB_PATCH_AUTO=0\n')
(install / 'LOCAL-FIX.txt').write_text('Local WeChat fix: shard paths, independent database keys, protected-directory handling.\nOriginal service backup: original-service-v1.1.0\n138 focused tests passed twice.\n',encoding='utf-8')
print('Deployed local repair. Executable SHA256:', actual_hash)
print('Original service backup:', backup)
