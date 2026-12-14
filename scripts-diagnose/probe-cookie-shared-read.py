import sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
import ctypes
from ctypes import wintypes

# Windows 以 FILE_SHARE_READ|WRITE|DELETE 打开被浏览器占用的 Cookies 文件，
# 用 ReadFile 直接读取字节到内存（不落地、不锁文件），验证能否绕过独占。
GENERIC_READ = 0x80000000
FILE_SHARE_READ = 0x1
FILE_SHARE_WRITE = 0x2
FILE_SHARE_DELETE = 0x4
OPEN_EXISTING = 3
FILE_ATTRIBUTE_NORMAL = 0x80
INVALID = ctypes.c_void_p(-1).value

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
k32.CreateFileW.restype = wintypes.HANDLE
k32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
k32.ReadFile.argtypes = [wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID]
k32.CloseHandle.argtypes = [wintypes.HANDLE]

def read_shared(path: Path) -> bytes:
    h = k32.CreateFileW(str(path), GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, None, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, None)
    if h == INVALID or not h:
        raise ctypes.WinError(ctypes.get_last_error())
    out = bytearray()
    try:
        buf = ctypes.create_string_buffer(1024 * 1024)
        got = wintypes.DWORD()
        while True:
            if not k32.ReadFile(h, buf, len(buf), ctypes.byref(got), None):
                raise ctypes.WinError(ctypes.get_last_error())
            if not got.value:
                break
            out.extend(buf.raw[:got.value])
    finally:
        k32.CloseHandle(h)
    return bytes(out)

for label, path in (
    ('edge-default', Path(r'C:\Users\34292\AppData\Local\Microsoft\Edge\User Data\Default\Network\Cookies')),
    ('chrome-default', Path(r'C:\Users\34292\AppData\Local\Google\Chrome\User Data\Default\Network\Cookies')),
):
    if not path.exists():
        print(label, 'MISSING')
        continue
    try:
        data = read_shared(path)
        print(label, 'READ_OK', 'bytes=', len(data), 'sqlite_header=', data[:16] == b'SQLite format 3\x00')
    except Exception as e:
        print(label, 'READ_FAIL', type(e).__name__, str(e)[:120])
