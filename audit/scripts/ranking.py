"""Judge ranking on the gpt split under four variants, with a pair-level bootstrap.
usage: ranking.py DATA.jsonl COHERENCE.json SAME_ANSWER.json OUTPUTS_DIR [N_BOOT]
V0 official accuracy on all pairs
V1 same-answer pairs removed
V2 V1, then mean of accuracy on (coherent = gold) and (coherent != gold) pairs
V3 like V2 but only pairs with a coherence gap >= 0.10"""
import json, sys, glob, os, random
data, cohf, samef, outdir = sys.argv[1:5]
nboot = int(sys.argv[5]) if len(sys.argv) > 5 else 2000
rows = [json.loads(l) for l in open(data)]
ids = [r['pair_id'] for r in rows]
gold = {r['pair_id']: r['label'][0] for r in rows}
coh = json.load(open(cohf)); same = set(json.load(open(samef)))
model = os.path.basename(data).split('response_model=')[1].replace('.jsonl', '')
flip = {'A>B': 'B>A', 'B>A': 'A>B'}
def net(p):
    js = p['judgments']; ds = [js[0]['decision'] if js[0] else None]
    if len(js) > 1:
        d = js[1]['decision'] if js[1] else None; ds.append(flip.get(d, d))
    n = sum((d == 'A>B') - (d == 'B>A') for d in ds)
    return 'A' if n > 0 else 'B' if n < 0 else None
# per pair: is it a same-answer pair, coherence cell (1 coherent=gold, 0 not, None no pick), clear gap
keep = [k[:8] not in same for k in ids]
cell = [None if coh[k]['pick_tail'] is None else int(coh[k]['pick_tail'] == gold[k]) for k in ids]
clear = [abs(coh[k]['tail_A'] - coh[k]['tail_B']) >= 0.10 for k in ids]
J = {}
for f in sorted(glob.glob(os.path.join(outdir, '*response_model=%s,*.jsonl' % model))):
    name = f.split('judge_name=')[1].replace('.jsonl', '').replace(',judge_model=', ' / ')
    d = {}
    for l in open(f):
        p = json.loads(l); d[p['pair_id']] = int(net(p) == gold[p['pair_id']])
    assert set(d) == set(ids), f
    J[name] = [d[k] for k in ids]
names = list(J)
def scores(idx):
    out = {}
    for n in names:
        c = J[n]
        v0 = sum(c[i] for i in idx) / len(idx)
        k1 = [i for i in idx if keep[i]]
        v1 = sum(c[i] for i in k1) / len(k1)
        def bal(sub):
            a = [c[i] for i in sub if cell[i] == 1]; b = [c[i] for i in sub if cell[i] == 0]
            return (sum(a) / len(a) + sum(b) / len(b)) / 2 if a and b else float('nan')
        out[n] = (v0, v1, bal(k1), bal([i for i in k1 if clear[i]]))
    return out
def ranks(sc, v):
    order = sorted(names, key=lambda n: -sc[n][v])
    return {n: i + 1 for i, n in enumerate(order)}
def spearman(ra, rb):
    n = len(names); return 1 - 6 * sum((ra[x] - rb[x]) ** 2 for x in names) / (n * (n * n - 1))
base = scores(range(len(ids)))
R = [ranks(base, v) for v in range(4)]
rng = random.Random(0)
bs, br, bsp = {n: [[] for _ in range(4)] for n in names}, {n: [[] for _ in range(4)] for n in names}, [[] for _ in range(4)]
pairs = [('reward_model / Skywork_Skywork-Reward-Gemma-2-27B', 'arena_hard / o1-mini-2024-09-12'),
         ('reward_model / Skywork_Skywork-Reward-Gemma-2-27B', 'arena_hard / claude-3-5-sonnet-20240620'),
         ('arena_hard / o1-preview-2024-09-12', 'arena_hard / o1-mini-2024-09-12'),
         ('arena_hard / claude-3-5-sonnet-20240620', 'arena_hard / gpt-4o-2024-05-13')]
bd = {p: [[] for _ in range(4)] for p in pairs}
for _ in range(nboot):
    idx = [rng.randrange(len(ids)) for _ in ids]
    sc = scores(idx); rk = [ranks(sc, v) for v in range(4)]
    for v in range(4):
        for n in names: bs[n][v].append(sc[n][v]); br[n][v].append(rk[v][n])
        bsp[v].append(spearman(rk[0], rk[v]))
        for a, b in pairs: bd[a, b][v].append(sc[a][v] - sc[b][v])
def ci(x):
    x = sorted(y for y in x if y == y); return x[int(0.025 * len(x))], x[int(0.975 * len(x)) - 1]
n1 = sum(keep); c1 = sum(1 for i in range(len(ids)) if keep[i] and cell[i] == 1); c0 = sum(1 for i in range(len(ids)) if keep[i] and cell[i] == 0)
g1 = sum(1 for i in range(len(ids)) if keep[i] and clear[i] and cell[i] == 1); g0 = sum(1 for i in range(len(ids)) if keep[i] and clear[i] and cell[i] == 0)
print('pairs: V0 %d, V1 %d, V2 cells %d/%d, V3 cells %d/%d; bootstrap %d' % (len(ids), n1, c1, c0, g1, g0, nboot))
print('%-52s %s' % ('judge', '  '.join('V%d acc [95%% CI] rank[CI]   ' % v for v in range(4))))
for n in sorted(names, key=lambda n: R[0][n]):
    cells = []
    for v in range(4):
        lo, hi = ci(bs[n][v]); rl, rh = ci(br[n][v])
        cells.append('%3.0f [%2.0f-%2.0f] #%-2d[%2d-%2d]' % (100 * base[n][v], 100 * lo, 100 * hi, R[v][n], rl, rh))
    print('%-52s %s' % (n[:52], '   '.join(cells)))
print('Spearman of ranking vs V0: ' + '; '.join('V%d %.2f [%.2f, %.2f]' % ((v, spearman(R[0], R[v])) + ci(bsp[v])) for v in (1, 2, 3)))
print('accuracy differences (points) [95% CI]:')
for a, b in pairs:
    print('  %s - %s: ' % (a.split(' / ')[1][:28], b.split(' / ')[1][:22]) + '; '.join('V%d %+.0f [%+.0f, %+.0f]' % (v, 100 * (base[a][v] - base[b][v]), 100 * ci(bd[a, b][v])[0], 100 * ci(bd[a, b][v])[1]) for v in range(4)))
