"""Timeline of a Claude Code session record: python timeline.py <session>.jsonl [brief]. Gap before each step, tokens so far; idle time = the gap before a user message that is not a task notification."""
import json,sys
sys.stdout.reconfigure(encoding="utf-8")
from datetime import datetime
P=lambda s: datetime.fromisoformat(s.replace('Z','+00:00'))
K=('input_tokens','cache_creation_input_tokens','cache_read_input_tokens','output_tokens')
path=sys.argv[1]; brief=len(sys.argv)>2
rows=[]; seen=set()
for l in open(path,encoding='utf-8'):
    e=json.loads(l)
    if not e.get('timestamp') or e.get('isSidechain'): continue
    t=P(e['timestamp']); ty=e.get('type')
    if ty=='assistant':
        m=e['message']; u=m.get('usage') or {}; new=m['id'] not in seen
        if m.get('model')=='<synthetic>': rows.append((t,'syn',m['id'],0,0,str(m.get('content'))[:80])); continue
        seen.add(m['id'])
        for c in m.get('content',[]):
            d=c.get('text','') if c['type']=='text' else (c['name']+' '+json.dumps(c['input'],ensure_ascii=False)) if c['type']=='tool_use' else c['type']
            rows.append((t,'A',m['id'],sum(u.get(k) or 0 for k in K),u.get('output_tokens') or 0,d))
    elif ty=='user':
        c=e['message']['content']
        if isinstance(c,list) and any(x.get('type')=='tool_result' for x in c): rows.append((t,'r','',0,0,'')); continue
        s=c if isinstance(c,str) else ' '.join(x.get('text','') for x in c)
        rows.append((t,'U','',0,0,('[meta] ' if e.get('isMeta') else '')+s))
rows.sort(key=lambda r:r[0])
tot={}; prev=rows[0][0]; last=None
for t,k,i,tok,out,d in rows:
    gap=(t-prev).total_seconds()
    if k=='A': tot[i]=tok
    if k in 'AU' or k=='syn' or gap>60:
        if not brief or k=='U' or gap>90:
            print(f"{t:%m-%d %H:%M:%S} +{gap:6.0f}s {k} n{len(tot):3} cum{sum(tot.values())/1e6:6.2f}M ctx{tok/1e3:5.0f}K | {' '.join(d.split())[:150]}")
    prev=t
print('TOTAL',len(tot),'msgs',round(sum(tot.values())/1e6,2),'M')
