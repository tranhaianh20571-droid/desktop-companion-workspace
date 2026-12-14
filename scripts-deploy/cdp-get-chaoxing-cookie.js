// 通过 Edge 的 CDP 读取已解密的 chaoxing Cookie，写到群务台并校验。
// 全程不打印任何 Cookie 值。
import http from 'node:http';

function getJSON(url) {
  return new Promise((resolve, reject) => {
    http.get(url, res => {
      let d = '';
      res.on('data', c => d += c);
      res.on('end', () => { try { resolve(JSON.parse(d)); } catch (e) { reject(e); } });
    }).on('error', reject);
  });
}

(async () => {
  const targets = await getJSON('http://127.0.0.1:9222/json/list');
  const page = targets.find(t => t.type === 'page' && t.url && t.url.includes('chaoxing.com'));
  if (!page) { console.error('NO_CHAOXING_PAGE'); process.exit(3); }
  console.error('page_title=' + page.title + ' url=' + page.url.slice(0, 80));
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  const pending = new Map();
  let seq = 0;
  ws.onmessage = ev => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) reject(new Error(JSON.stringify(msg.error)));
      else resolve(msg.result);
    }
  };
  await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++seq;
    pending.set(id, { resolve, reject });
    ws.send(JSON.stringify({ id, method, params }));
  });
  await send('Network.enable');
  const { cookies } = await send('Network.getAllCookies');
  const selected = cookies.filter(c => /(^|\.)chaoxing\.com$/.test(c.domain) || c.domain.includes('chaoxing'));
  const cookieHeader = selected.map(c => `${c.name}=${c.value}`).join('; ');
  console.error('cookie_count=' + selected.length + ' cookie_header_len=' + cookieHeader.length + ' domains=' + JSON.stringify([...new Set(selected.map(c => c.domain))]));
  if (!selected.length || !cookieHeader) { console.error('NO_CHAOXING_COOKIE'); process.exit(2); }
  process.stdout.write(cookieHeader);
  ws.close();
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
