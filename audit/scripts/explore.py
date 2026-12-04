import json, sys, collections
for p in sys.argv[1:]:
    rows=[json.loads(l) for l in open(p)]
    print(p.split('=')[-1], len(rows))
    print(' keys', {k:type(v).__name__ for k,v in rows[0].items()})
    print(' label', collections.Counter(r['label'] for r in rows))
    print(' source', collections.Counter(r['source'] for r in rows))
    for k in rows[0]:
        if k not in('question','response_A','response_B','label','source','pair_id'):
            vals=[json.dumps(r[k])[:60] for r in rows]
            print(' ',k, collections.Counter(vals).most_common(4))
    print(' uniq orig', len({r.get('original_id') for r in rows}), 'uniq q', len({r['question'] for r in rows}))
