from pathlib import Path
import hashlib
import json
import urllib.request
import zipfile

root = Path(__file__).parent
items = [
    ('qq-framework-download-20261117', 'NapCat.Framework.zip', 'https://github.com/XingYunStar/NapCatQQ/releases/download/v4.18.42/NapCat.Framework.zip', '118d66bb4849b7fcec05a4cafc9e33ed44f9236d56661f7097aba2ab3081df2e'),
    ('qq-liteloader-download-20261117', 'LiteLoaderQQNT.zip', 'https://github.com/LiteLoaderQQNT/LiteLoaderQQNT/releases/download/1.4.1/LiteLoaderQQNT.zip', '3b2d9b7214bdfef16d5007b1f277a9f70688785ba11fc03ef091aa8214cdc343'),
]
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for dirname, filename, url, expected in items:
    folder = root / dirname
    folder.mkdir(exist_ok=True)
    archive = folder / filename
    if not archive.is_file():
        with opener.open(url, timeout=60) as response, archive.open('xb') as output:
            while block := response.read(1024 * 1024):
                output.write(block)
    actual = hashlib.sha256(archive.read_bytes()).hexdigest()
    if actual != expected:
        raise SystemExit('Download checksum mismatch: ' + filename)
    unpack = root / (dirname + '-unpacked')
    unpack.mkdir(exist_ok=False)
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            target = (unpack / info.filename).resolve()
            if not target.is_relative_to(unpack.resolve()) or info.file_size > 200 * 1024 * 1024:
                raise SystemExit('Unsafe archive member')
        z.extractall(unpack)
    print(json.dumps({'file':filename, 'bytes':archive.stat().st_size, 'sha256':actual, 'unpacked':str(unpack)}, ensure_ascii=False), flush=True)
