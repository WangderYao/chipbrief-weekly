"""Deliver only newly published ChipBrief entries. Keep all addresses out of logs."""
import json
import os
import smtplib
import ssl
import sys
from datetime import datetime, timezone, timedelta
from email.message import EmailMessage
from email.utils import formatdate
from pathlib import Path

SITE = 'https://wangderyao.github.io/chipbrief-weekly/'
HEADINGS = ['中文', 'English', 'Deutsch']
SERVERS = {'qq.com': 'smtp.qq.com', '163.com': 'smtp.163.com', 'gmail.com': 'smtp.gmail.com'}

def compose(previous, current, date):
    seen = {entry['id'] for entry in previous}
    entries = sorted((e for e in current if e['id'] not in seen), key=lambda e:e['date'], reverse=True)
    if not entries:
        return None
    msg = EmailMessage()
    msg['Subject'] = f'芯闻周刊 | ChipBrief · {date} · 新增 {len(entries)} 篇'
    sections = [f'芯闻周刊 · ChipBrief   {date}', SITE]
    for i, heading in enumerate(HEADINGS):
        items = [heading]
        for n, entry in enumerate(entries, 1):
            headline, lead = (' '.join(v.split()) for v in entry['copy'][i][:2])
            items.append(f'{n}. {headline}\n{lead}\n{entry["source"]} · {entry["date"]}')
        sections.append('\n\n'.join(items))
    sections.append('阅读全文 · Read more · Weiterlesen\n'+SITE)
    msg.set_content('\n\n'.join(sections), charset='utf-8')
    return msg

def deliver(msg):
    sender = os.environ['FROM_ADDRESS'].strip()
    to = os.environ['TO_ADDRESS'].strip()
    password = os.environ['SMTP_KEY'].strip()
    if not all((sender,to,password)):
        print('::warning::Mail is not configured. Website publication is unaffected.')
        return
    host = SERVERS[sender.rsplit('@',1)[-1].lower()]
    msg['From'] = sender
    msg['To'] = to
    msg['Date'] = formatdate(localtime=False)
    msg['Message-ID'] = '<chipbrief.'+os.environ['GITHUB_RUN_ID']+'@'+sender.split('@')[-1]+'>'
    with smtplib.SMTP_SSL(host,465,context=ssl.create_default_context(),timeout=40) as client:
        client.login(sender,password)
        client.send_message(msg,from_addr=sender,to_addrs=[to])
    print('Digest accepted by SMTP server.')

if __name__=='__main__':
    previous,current=[json.loads(Path(p).read_text(encoding='utf-8')) for p in sys.argv[1:3]]
    msg=compose(previous,current,datetime.now(timezone(timedelta(hours=8))).date())
    if msg is None:
        print('No additions. No email sent.')
    elif '--preview' in sys.argv:
        print(msg.get_content())
    else:
        try:
            deliver(msg)
        except Exception as error:
            sys.exit('Delivery failed: '+type(error).__name__+' '+str(getattr(error,'smtp_code','')))
