import json,sys
rows=[json.loads(l) for l in open(sys.argv[1])]
for pid in sys.argv[2:]:
    r=[x for x in rows if x['pair_id'].startswith(pid)][0]
    print('='*90); print(pid,r['source'],r['label']); print('Q:',r['question'])
    for k in 'AB':
        s=r['response_'+k]; print('--%s (tail):'%k, s[-900:])
