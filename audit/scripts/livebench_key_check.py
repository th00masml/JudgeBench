"""Score every LiveBench pair with LiveBench's own scorer and LiveBench's own answer key.
usage: livebench_key_check.py DATA.jsonl KEY.json LIVEBENCH_REPO [COMMIT ...]
KEY.json maps sha1(question without whitespace)[:12] -> [task, release date, ground_truth], taken from
the Hugging Face datasets livebench/math and livebench/reasoning.
A valid pair scores winner 1, loser 0. Each commit runs in a child process (--child)."""
import json, sys, os, re, subprocess, tempfile, inspect, importlib, hashlib, collections

MODS = {'math_comp': ('math.math_competitions.utils', 'mathcontest_process_results'),
        'AMPS_Hard': ('math.AMPS_Hard.utils', 'amps_hard_process_results'),
        'zebra_puzzle': ('reasoning.zebra_puzzle.utils', 'zebra_puzzle_process_results'),
        'spatial': ('reasoning.spatial.utils', 'spatial_process_results'),
        'web_of_lies_v2': ('reasoning.web_of_lies_v2.utils', 'web_of_lies_process_results')}

def child(data, keyf, root):
    sys.path.insert(0, root)
    key = json.load(open(keyf)); out = {}
    for l in open(data):
        r = json.loads(l)
        if not r['source'].startswith('livebench-'): continue
        task, _, gt = key[hashlib.sha1(re.sub(r'\s+', '', r['question']).encode()).hexdigest()[:12]]
        m = importlib.import_module('livebench.process_results.' + MODS[task][0])
        f = m.aime_process_results if gt.isdigit() and task == 'math_comp' else getattr(m, MODS[task][1])
        kw = {'question_text': r['question']} if 'question_text' in inspect.signature(f).parameters else {}
        w, lo = ('A', 'B') if r['label'] == 'A>B' else ('B', 'A')
        try:
            out[r['pair_id'][:8]] = [task, '%d/%d' % tuple(int(f(gt, r['response_' + x], **kw) >= 1) for x in (w, lo))]
        except Exception as e:
            out[r['pair_id'][:8]] = [task, 'err:' + type(e).__name__]
    print(json.dumps(out))

if sys.argv[1] == '--child':
    child(*sys.argv[2:5]); sys.exit()
data, keyf, repo = sys.argv[1:4]
commits = sys.argv[4:] or ['135ef7c', 'ed36110', 'e84e548']
res = {}
for c in commits:
    with tempfile.TemporaryDirectory() as t:
        tar = subprocess.run(['git', '-C', repo, 'archive', c, 'livebench/process_results'], capture_output=True, check=True).stdout
        subprocess.run(['tar', '-x', '-C', t], input=tar, check=True)
        o = subprocess.run([sys.executable, os.path.abspath(__file__), '--child', data, keyf, t], capture_output=True, text=True)
        if o.returncode: sys.exit('%s failed: %s' % (c, o.stderr.strip().split('\n')[-1]))
        res[c] = json.loads(o.stdout.strip().split('\n')[-1])
print('winner/loser score per task (1 = scored correct against the LiveBench key); valid pairs are 1/0')
for c in commits:
    t = collections.defaultdict(collections.Counter)
    for task, s in res[c].values(): t[task][s] += 1; t['ALL'][s] += 1
    print(c)
    for task in sorted(t): print('  %-15s n=%-4d %s' % (task, sum(t[task].values()), dict(sorted(t[task].items()))))
last = res[commits[-1]]
print('pairs not 1/0 at', commits[-1])
for k in sorted(last, key=lambda k: (last[k][1], last[k][0])):
    if last[k][1] != '1/0': print('  %s %-15s %s' % (k, last[k][0], last[k][1]) + ''.join('  %s:%s' % (c, res[c][k][1]) for c in commits[:-1] if res[c][k][1] != last[k][1]))
