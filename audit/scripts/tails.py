import json,sys
rows=[json.loads(l) for l in open(sys.argv[1])]
n=int(sys.argv[2])
for pid in sys.argv[3:]:
    r=[x for x in rows if x['pair_id'].startswith(pid)][0]
    w='A' if r['label']=='A>B' else 'B'; l='B' if w=='A' else 'A'
    print('='*80); print(pid,r['source'],'| Qtail:',r['question'].strip()[-150:].replace('\n',' '))
    print('  WIN :',repr(r['response_'+w].rstrip()[-n:])); print('  LOSE:',repr(r['response_'+l].rstrip()[-n:]))
