import http.server
from pathlib import Path
import sys
import urllib.parse

root = Path(sys.argv[1])
values = dict(line.split('=', 1) for line in (root / '.env').read_text(encoding='utf-8').splitlines() if '=' in line and not line.startswith('#'))
class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/open':
            self.send_error(404)
            return
        self.send_response(302)
        self.send_header('Location', 'http://127.0.0.1:8766/?token=' + urllib.parse.quote(values['NOTICEHUB_WEB_TOKEN'], safe=''))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
    def log_message(self, *args):
        pass
server = http.server.HTTPServer(('127.0.0.1', 8767), Handler)
server.timeout = 120
print('Local console authentication handoff ready', flush=True)
server.handle_request()
server.server_close()
