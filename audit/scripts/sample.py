import json, sys, random, collections
src, out = sys.argv[1], sys.argv[2]
rows=[json.loads(l) for l in open(src)]
by=collections.defaultdict(list)
for r in rows: by[r['source']].append(r)
rng=random.Random(20261204)
quota={'livebench-reasoning':28,'livebench-math':16,'livecodebench':12}
picked=[]
for s in sorted(by):
    k=quota.get(s,3)
    picked+=rng.sample(by[s],k)
# 14 mmlu cats*3=42 +56 =98; add 2 more mmlu at random
rest=[r for r in rows if r['source'].startswith('mmlu') and r not in picked]
picked+=rng.sample(rest,2)
ids={r['pair_id'] for r in picked}
json.dump({'dev':sorted(ids)}, open(out,'w'))
print(len(ids), collections.Counter(r['source'] for r in picked))
