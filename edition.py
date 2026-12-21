"""Monday issue state. No addresses, passwords or article bodies in the ledger."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json, os, subprocess, sys

ledger = Path('.chipbrief.json')
news = Path('docs/news.json')
def monday():
    today=datetime.now(timezone(timedelta(hours=8))).date()
    return str(today-timedelta(days=today.weekday()))
def load():
    return json.loads(ledger.read_text()) if ledger.exists() else {}
def save(state):
    ledger.write_text(json.dumps(state,indent=2)+'\n')
def action(state,week):
    if state.get('week')!=week:
        if state and not state.get('complete'):
            print('::warning::Unfinished earlier issue; check the previous delivery log')
        return 'prepare'
    return 'done' if state.get('complete') else 'resume'
def record(before,after,week):
    prior={n['id']:n for n in before}
    current={n['id']:n for n in after}
    if any(current.get(k)!=v for k,v in prior.items()):
        raise ValueError('Existing news changed during generation')
    return dict(week=week,ids=[k for k in current if k not in prior],delivery={},complete=False)
def commit(state):
    save(state)
    subprocess.run(['git','add',str(ledger)],check=True)
    subprocess.run(['git','commit','-m','Record ChipBrief delivery status '+state['week']],check=True)
    subprocess.run(['git','push','origin','HEAD:main'],check=True)
def send():
    import digest
    state=load()
    if action(state,monday())=='done':return
    if state['week']!=monday():raise ValueError('Week mismatch')
    rows=[n for n in json.loads(news.read_text()) if n['id'] in state['ids']]
    if len(rows)!=len(state['ids']):raise ValueError('Missing published news')
    if not rows:
        print('No additions, no email required')
        state['complete']=True
        commit(state)
        return
    if not all(os.getenv(k,'').strip() for k in ['FROM_ADDRESS','TO_ADDRESS','TO_ADDRESS_2','SMTP_KEY']):
        raise RuntimeError('Check required mail secrets')
    def progress(number,status=None):
        key=str(number)
        if status is None:return state['delivery'].get(key)
        state['delivery'][key]=status
        commit(state)
    digest.deliver(digest.compose([],rows,state['week']),progress)
    if any(state['delivery'].get(str(i))!='accepted' for i in [1,2]):
        raise RuntimeError('Unconfirmed delivery; inspect before resending')
    state['complete']=True
    commit(state)
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='gate':
        result=action(load(),monday()) if sys.argv[2]=='true' else 'prepare'
        print('Issue',monday(),result)
        with open(os.environ['GITHUB_OUTPUT'],'a') as f:print('action='+result,file=f)
    elif cmd=='stage':
        if action(load(),monday())!='prepare':raise ValueError('Edition already exists')
        before=json.loads(subprocess.check_output(['git','show','HEAD:docs/news.json']))
        state=record(before,json.loads(news.read_text()),monday())
        print('New entries:',len(state['ids']))
        save(state)
    elif cmd=='send':send()
