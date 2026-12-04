"""Run LiveBench's own scorers, at several points of its history, on the same-answer pairs.
usage: livebench_scorer_check.py DATA.jsonl SAME_ANSWER.json LIVEBENCH_REPO [COMMIT ...]
JudgeBench ships no answer key. The ground truth passed to the scorer is the final answer the two
responses share, which is correct if the JudgeBench label is right about the winner.
Each commit runs in a child process (pass --child to run one extracted snapshot)."""
import json, sys, os, re, subprocess, tempfile, inspect, importlib

def shared_answer(r):
    q, a = r['question'], r['response_A']
    if 'duplicate that letter' in q:
        return 'amc', re.findall(r'(?<![A-Za-z])([A-E])\1{3,}(?![A-Za-z])', a)[-1]
    if '\\boxed' in q:
        i = a.rfind('\\boxed{'); j = i + 7; d = 1
        while d: d += (a[j] == '{') - (a[j] == '}'); j += 1
        return 'amps', a[i + 7:j - 1]
    b = [x for x in re.findall(r'\*{2,3}([^*\n]{1,60}?)\*{2,3}', a) if x.strip()]
    return ('zebra' if '***' in q else 'spatial'), b[-1].strip().lower()

def child(data, samef, root):
    sys.path.insert(0, root)
    P = 'livebench.process_results.'
    mods = {'amc': ('math.math_competitions.utils', 'mathcontest_process_results'),
            'amps': ('math.AMPS_Hard.utils', 'amps_hard_process_results'),
            'zebra': ('reasoning.zebra_puzzle.utils', 'zebra_puzzle_process_results'),
            'spatial': ('reasoning.spatial.utils', 'spatial_process_results')}
    same = set(json.load(open(samef))); out = {}
    for l in open(data):
        r = json.loads(l)
        if r['pair_id'][:8] not in same or r['source'].startswith('mmlu'): continue
        kind, gt = shared_answer(r)
        try:
            f = getattr(importlib.import_module(P + mods[kind][0]), mods[kind][1])
            def run(resp):
                kw = {'question_text': r['question']} if 'question_text' in inspect.signature(f).parameters else {}
                return int(f(gt, resp, **kw) >= 1)
            w, lo = ('A', 'B') if r['label'] == 'A>B' else ('B', 'A')
            out[r['pair_id'][:8]] = [kind, gt[:20], run(r['response_' + w]), run(r['response_' + lo])]
        except Exception as e:
            out[r['pair_id'][:8]] = [kind, gt[:20], 'err', type(e).__name__]
    print(json.dumps(out))

if sys.argv[1] == '--child':
    child(*sys.argv[2:5]); sys.exit()
data, samef, repo = sys.argv[1:4]
commits = sys.argv[4:] or ['135ef7c', 'ed36110', 'e84e548']
res = {}
for c in commits:
    with tempfile.TemporaryDirectory() as t:
        tar = subprocess.run(['git', '-C', repo, 'archive', c, 'livebench/process_results'], capture_output=True, check=True).stdout
        subprocess.run(['tar', '-x', '-C', t], input=tar, check=True)
        o = subprocess.run([sys.executable, os.path.abspath(__file__), '--child', data, samef, t], capture_output=True, text=True)
        res[c] = json.loads(o.stdout.strip().split('\n')[-1]) if o.returncode == 0 else {}
        if o.returncode: print(c, 'failed:', o.stderr.strip().split('\n')[-1])
ids = sorted(next(v for v in res.values() if v), key=lambda k: res[commits[0]].get(k, ['z'])[0])
print('winner/loser score under LiveBench scorer at each commit (1 = scored correct)')
print('%-9s %-8s %-20s ' % ('pair', 'task', 'shared answer') + '  '.join(commits))
tally = {c: {} for c in commits}
for k in ids:
    cells = []
    for c in commits:
        v = res[c].get(k)
        s = '%s/%s' % (v[2], v[3]) if v else '-'
        cells.append('%-7s' % s); tally[c][s] = tally[c].get(s, 0) + 1
    v = res[commits[0]].get(k) or next(res[c][k] for c in commits if k in res[c])
    print('%-9s %-8s %-20s ' % (k, v[0], v[1]) + '  '.join(cells))
for c in commits: print(c, 'winner/loser tallies:', tally[c])
