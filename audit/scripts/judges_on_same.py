"""Judge results on the same-final-answer pairs vs the remaining pairs (gpt split).
usage: judges_on_same.py OUTPUTS_DIR same_answer_pairs_gpt.json
Verdict per pair follows utils/metrics.py: both orderings are combined, correct only if net > 0."""
import json, sys, glob, os
outdir, idsf = sys.argv[1], sys.argv[2]
same = set(json.load(open(idsf)))
flip = {'A>B': 'B>A', 'B>A': 'A>B'}
def verdict(p):
    js = p['judgments']
    ds = [js[0]['decision'] if js[0] else None]
    if len(js) > 1:
        d2 = js[1]['decision'] if js[1] else None
        ds.append(flip.get(d2, d2))
    c = sum((d == p['label']) - (d == flip[p['label']]) for d in ds)
    return 'ok' if c > 0 else 'bad' if c < 0 else 'tie'
def cnt(ps):
    v = [verdict(p) for p in ps]
    return v.count('ok'), v.count('tie'), v.count('bad'), len(v)
rows = []
for f in sorted(glob.glob(os.path.join(outdir, '*response_model=gpt-4o-2024-05-13*.jsonl'))):
    ps = [json.loads(l) for l in open(f)]
    assert len(ps) == 350 and len({p['pair_id'] for p in ps}) == 350, 'judge file does not cover the split: ' + f
    name = f.split('judge_name=')[1].replace('.jsonl', '').replace(',judge_model=', ' / ')
    s = [p for p in ps if p['pair_id'][:8] in same]
    lb = [p for p in ps if p['pair_id'][:8] not in same and p['source'] in ('livebench-reasoning', 'livebench-math')]
    rows.append((name, cnt(s), cnt(lb), cnt(ps)))
rows.sort(key=lambda r: -r[3][0] / r[3][3])
print('%-62s %-18s %-14s %s' % ('judge', 'same-answer ok/tie/bad', 'other LiveBench', 'all 350'))
tot = [0, 0, 0, 0]
for name, s, lb, a in rows:
    for i in range(4): tot[i] += s[i]
    print('%-62s %2d/%2d/%2d of %2d %3.0f%%   %3.0f%% of %3d   %3.0f%%' % (name[:62], s[0], s[1], s[2], s[3], 100 * s[0] / s[3], 100 * lb[0] / lb[3], lb[3], 100 * a[0] / a[3]))
print('pooled same-answer: ok %d tie %d bad %d of %d' % tuple(tot))
