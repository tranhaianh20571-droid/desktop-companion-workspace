from pathlib import Path
import hashlib
import json
import shutil

root = Path(__file__).parent
install = Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
source = root / 'qq-framework-download-20261117-unpacked'
target = install / 'desktop-qq-framework'
if target.exists():
    raise SystemExit('Framework install directory already exists')
required = ('napimain.exe', 'napiloader.dll', 'nativeLoader.cjs', 'napcat.mjs')
if not all((source / name).is_file() for name in required):
    raise SystemExit('Required Framework entry missing')
shutil.copytree(source, target)
for file in source.rglob('*'):
    if file.is_file():
        copied = target / file.relative_to(source)
        if hashlib.sha256(file.read_bytes()).digest() != hashlib.sha256(copied.read_bytes()).digest():
            raise SystemExit('Copied Framework checksum mismatch')
values = dict(line.split('=',1) for line in (install / '.env').read_text(encoding='utf-8').splitlines() if '=' in line and not line.startswith('#'))
config = target / 'config' / 'onebot11.json'
config.write_text(json.dumps({'network':{'httpServers':[{'name':'noticehub-api','enable':True,'host':'127.0.0.1','port':3001,'enableCors':False,'enableWebsocket':False,'messagePostFormat':'array','token':values.get('NOTICEHUB_NAPCAT_API_TOKEN') or values['NOTICEHUB_ONEBOT_TOKEN']}], 'httpClients':[{'name':'noticehub-events','enable':True,'url':'http://127.0.0.1:8765/onebot/event','messagePostFormat':'array','reportSelfMessage':False,'token':values['NOTICEHUB_ONEBOT_TOKEN'],'debug':False}], 'websocketServers':[], 'websocketClients':[]},'musicSignUrl':'','enableLocalFile2Url':False,'parseMultMsg':False},ensure_ascii=False,indent=2),encoding='utf-8')
backup = install / 'desktop-qq-backup-20261117'
backup.mkdir(exist_ok=False)
shutil.copy2(install / '.env', backup / 'noticehub.env')
for version in ('9.9.36-53644','9.9.37-54395'):
    package = Path('D:/versions') / version / 'resources/app/package.json'
    if package.is_file():
        shutil.copy2(package, backup / (version + '-package.json'))
print('Framework installed and checksummed:', target)
print('QQ package entry files backed up; not modified')
