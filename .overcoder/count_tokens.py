import json,sys
for p in sys.argv[1:]:
    seen={};calls=0;tools={}
    for l in open(p,encoding='utf-8'):
        e=json.loads(l)
        if e.get('type')!='assistant':continue
        m=e['message'];u=m.get('usage') or {}
        seen[m['id']]=sum(u.get(k,0) or 0 for k in('input_tokens','cache_creation_input_tokens','cache_read_input_tokens','output_tokens'))
        for c in m.get('content',[]):
            if c.get('type')=='tool_use':
                calls+=1;n=c['name'];tools[n]=tools.get(n,0)+1
                if n=='Read':print('  Read',c['input'].get('file_path'))
    print(p[-50:],'%.2f M'%(sum(seen.values())/1e6),len(seen),'msgs',calls,'calls',tools)
