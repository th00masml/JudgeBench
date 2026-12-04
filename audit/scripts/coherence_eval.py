"""Join the blind coherence coding with gold labels and judge decisions.
usage: coherence_eval.py DATA.jsonl COHERENCE.json OUTPUTS_DIR"""
import json, sys, glob, os, collections
data, cohf, outdir = sys.argv[1:4]
coh = json.load(open(cohf))
model = os.path.basename(data).split('response_model=')[1].replace('.jsonl', '')
rows = {}
for l in open(data):
    r = json.loads(l); rows[r['pair_id']] = r
gold = {k: r['label'][0] for k, r in rows.items()}
fam = lambda s: 'mmlu-pro' if s.startswith('mmlu') else s
def margin(v, kind): return abs(v[kind + '_A'] - v[kind + '_B'])
print('1) coherence pick vs gold')
for kind in ('tail', 'full'):
    for thr in (0.0, 0.10):
        c = collections.defaultdict(lambda: [0, 0])
        for k, v in coh.items():
            p = v['pick_' + kind]
            if p is None or margin(v, kind) < thr: continue
            for f in (fam(v['source']), 'ALL'):
                c[f][0] += p == gold[k]; c[f][1] += 1
        print('  %s score, margin>=%.2f: ' % (kind, thr) + '; '.join('%s %d/%d (%.0f%%)' % (f, c[f][0], c[f][1], 100 * c[f][0] / c[f][1]) for f in ['mmlu-pro', 'livebench-reasoning', 'livebench-math', 'livecodebench', 'ALL']))
flip = {'A>B': 'B>A', 'B>A': 'A>B'}
def net(p):
    js = p['judgments']; ds = [js[0]['decision'] if js[0] else None]
    if len(js) > 1:
        d = js[1]['decision'] if js[1] else None; ds.append(flip.get(d, d))
    n = sum((d == 'A>B') - (d == 'B>A') for d in ds)
    return 'A' if n > 0 else 'B' if n < 0 else None
print('2) judges, tail score. acc = official accuracy; agree = share of decided verdicts that pick the more coherent response')
print('   %-58s %5s %6s | acc when coherent=gold / coherent!=gold | same, margin>=0.10' % ('judge', 'acc', 'agree'))
res = []
for f in sorted(glob.glob(os.path.join(outdir, '*response_model=%s,*.jsonl' % model))):
    name = f.split('judge_name=')[1].replace('.jsonl', '').replace(',judge_model=', ' / ')
    ok = n = ag = dec = 0; s = {(t, g): [0, 0] for t in (0, 1) for g in (0, 1)}
    assert {json.loads(l)['pair_id'] for l in open(f)} == set(gold), 'judge file does not cover the split: ' + f
    for l in open(f):
        p = json.loads(l); k = p['pair_id']; v = coh[k]; j = net(p); n += 1; ok += j == gold[k]
        cp = v['pick_tail']
        if cp is None: continue
        if j: dec += 1; ag += j == cp
        for t in (0, 1):
            if t and margin(v, 'tail') < 0.10: continue
            s[t, cp == gold[k]][0] += j == gold[k]; s[t, cp == gold[k]][1] += 1
    res.append((ok / n, name, ag / dec, s))
pc = lambda x: '%3.0f%% (n=%d)' % (100 * x[0] / x[1], x[1])
for acc, name, agr, s in sorted(res, reverse=True):
    print('   %-58s %4.0f%% %5.0f%% | %s / %s | %s / %s' % (name[:58], 100 * acc, 100 * agr, pc(s[0, True]), pc(s[0, False]), pc(s[1, True]), pc(s[1, False])))
