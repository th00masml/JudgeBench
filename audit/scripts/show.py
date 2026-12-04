import json, sys
src, idsf, mode = sys.argv[1], sys.argv[2], sys.argv[3]
sel = sys.argv[4:]  # source prefixes or indexes
ids=json.load(open(idsf))['dev']
rows=[json.loads(l) for l in open(src)]
rows=[r for r in rows if r['pair_id'] in ids]
rows.sort(key=lambda r:(r['source'],r['pair_id']))
def clip(s,a,b):
    s=s.strip()
    return s if len(s)<=a+b+20 else s[:a]+' [...%d...] '%(len(s)-a-b)+s[-b:]
for i,r in enumerate(rows):
    if sel and not any(r['source'].startswith(x) or str(i)==x for x in sel): continue
    print('='*100); print('#%d %s %s LABEL=%s lenA=%d lenB=%d'%(i,r['source'],r['pair_id'][:8],r['label'],len(r['response_A']),len(r['response_B'])))
    if mode=='full':
        print('Q:',r['question']); print('--A:',r['response_A']); print('--B:',r['response_B'])
    else:
        qa,qb,ra,rb=[int(x) for x in mode.split(',')]
        print('Q:',clip(r['question'],qa,qb)); print('--A:',clip(r['response_A'],ra,rb)); print('--B:',clip(r['response_B'],ra,rb))
