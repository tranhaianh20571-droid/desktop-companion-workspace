import sys, json, base64
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')

edge_ls = Path(r'C:\Users\34292\AppData\Local\Microsoft\Edge\User Data\Local State')
chrome_ls = Path(r'C:\Users\34292\AppData\Local\Google\Chrome\User Data\Local State')
for label, p in (('edge', edge_ls), ('chrome', chrome_ls)):
    if not p.exists():
        print(label, 'NO_LOCAL_STATE'); continue
    try:
        data = json.loads(p.read_text(encoding='utf-8'))
    except Exception as e:
        print(label, 'PARSE_FAIL', type(e).__name__); continue
    oc = data.get('os_crypt', {})
    keys = list(oc.keys())
    ab = oc.get('app_bound_encrypted_key', '')
    print(label, 'os_crypt_keys=', keys)
    print(label, 'has_app_bound=', bool(ab), 'ab_prefix=', ab[:6] if ab else '')
    if ab:
        raw = base64.b64decode(ab)
        print(label, 'ab_decoded_len=', len(raw), 'magic=', raw[:4])
