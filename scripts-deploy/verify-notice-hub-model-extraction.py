from pathlib import Path
import datetime as dt
import json
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).parent / 'notice-hub-source'
sys.path.insert(0, str(root))
from noticehub.platform.config import Settings, parse_env_file
from noticehub.ingest.summarizer import build_digest

install = Path(r'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0')
values = parse_env_file(install / '.env')
settings = Settings.from_env(env=values)
urllib.request.install_opener(urllib.request.build_opener(urllib.request.ProxyHandler({})))
now = dt.datetime.now().replace(microsecond=0)
deadline = (now + dt.timedelta(days=1)).replace(hour=18, minute=0, second=0)
text = f'【测试通知】请全体同学于{deadline:%Y年%m月%d日18:00}前提交课程实验报告，上传到教学平台，逾期不再接收。'
record = dict(msg_id='synthetic-verification-only', ts=now.isoformat(), received_at=now.isoformat(), content=text, sender_name='测试通知', sender_id='synthetic', group_id='synthetic', group_name='合成验收通知', source='wechat', event='GROUP_MESSAGE_CREATE')
for round_number in (1, 2):
    digest = build_digest(settings, [record], now=now)
    items = [{key: item.get(key) for key in ('summary', 'action', 'deadline', 'category')} for item in digest.items]
    result = dict(round=round_number, model=settings.dashscope_model, llm_used=digest.llm_used, llm_error=digest.llm_error, items=items, database_written=False)
    output = json.dumps(result, ensure_ascii=False, default=str)
    for key in ('NOTICEHUB_LLM_API_KEY', 'NOTICEHUB_WEB_TOKEN', 'NOTICEHUB_ONEBOT_TOKEN'):
        if values.get(key):
            output = output.replace(values[key], '[REDACTED]')
    print(output, flush=True)
    if not digest.llm_used or digest.llm_error or not items:
        raise SystemExit('Model extraction verification failed')
    if not any('报告' in str(item.get('summary', '')) + str(item.get('action', '')) and deadline.strftime('%Y-%m-%d') in str(item.get('deadline', '')) and '18:00' in str(item.get('deadline', '')) for item in items):
        raise SystemExit('Extracted action or deadline did not match the synthetic notice')
print('PASS: two live model extraction checks; no database writes', flush=True)
