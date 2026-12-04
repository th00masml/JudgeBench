import json,sys,re
src,idsf,pref=sys.argv[1:4]
ids=set(json.load(open(idsf))['dev'])
rows=[json.loads(l) for l in open(src)]
rows=[r for r in rows if r['pair_id'] in ids and r['source'].startswith(pref)]
rows.sort(key=lambda r:(r['source'],r['pair_id']))
def fin(s):
    b=re.findall(r'\*\*\*?([^*\n]{1,80})\*\*\*?',s)
    box=re.findall(r'\\boxed\{(.{1,60}?)\}\s*\$?',s)
    return (b[-1].strip() if b else None, box[-1] if box else None, s.strip()[-70:].replace('\n',' '))
for r in rows:
    q=r['question'].strip()
    print('%s %s | Q[%d]: %s ... %s'%(r['pair_id'][:8],r['label'],len(q),q[:110].replace('\n',' '),q[-170:].replace('\n',' ')))
    for k in 'AB':
        print('   %s len=%d %s'%(k,len(r['response_'+k]),fin(r['response_'+k])))
