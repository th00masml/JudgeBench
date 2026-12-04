import json,sys,re
rows=[json.loads(l) for l in open(sys.argv[1])]
for pid in sys.argv[2:]:
    r=[x for x in rows if x['pair_id'].startswith(pid)][0]
    q=r['question']; i=q.find('(A)'); print(pid, r['label']); print(q[max(0,i-300):q.find('If you cannot')])
