import os
from pathlib import Path
import sys
import json
import datetime
root=Path(__file__).parent/'notice-hub-source'
sys.path.insert(0,str(root))
from noticehub.receivers.wechat_receiver import fetch_messages
db_storage = os.environ.get('WECHAT_DB_STORAGE', r'D:\xwechat_files\<your-wxid>\db_storage')
chatroom_id = os.environ.get('WECHAT_CHATROOM_ID', '<chatroom-id>@chatroom')
group_label = os.environ.get('WECHAT_GROUP_NAME', '<group-name>')
records=fetch_messages(db_storage,{chatroom_id},since_ts=0)
print(json.dumps({'group':group_label,'text_message_count':len(records),'latest_message_at':datetime.datetime.fromtimestamp(max(r['ts'] for r in records)).isoformat() if records else None},ensure_ascii=False))
