"""Label-blind coherence coding. Never reads the `label` field.
usage: coherence_code.py TARGET.jsonl REFERENCE.jsonl OUT.json
Score of a response = share of its word bigrams never seen in the reference text
(responses of the other split plus the questions of both files). Lower = more coherent.
Both responses of a pair answer the same question, so topic vocabulary cancels in the comparison."""
import json, sys, re
tgt, ref, out = sys.argv[1:4]
def toks(s): return re.findall(r"[a-z]+(?:'[a-z]+)?", s.lower())
def bigrams(t): return list(zip(t, t[1:]))
T = [json.loads(l) for l in open(tgt)]
R = [json.loads(l) for l in open(ref)]
seen = set()
for r in R:
    for k in ('question', 'response_A', 'response_B'): seen.update(bigrams(toks(r[k])))
for r in T: seen.update(bigrams(toks(r['question'])))
def score(s, tail=None):
    t = toks(s)
    if tail: t = t[-tail:]
    b = bigrams(t)
    return sum(x not in seen for x in b) / len(b) if b else 1.0
res = {}
for r in T:
    a, b = score(r['response_A']), score(r['response_B'])
    ta, tb = score(r['response_A'], 120), score(r['response_B'], 120)
    res[r['pair_id']] = {'source': r['source'], 'full_A': round(a, 4), 'full_B': round(b, 4),
                         'tail_A': round(ta, 4), 'tail_B': round(tb, 4),
                         'pick_full': 'A' if a < b else 'B' if b < a else None,
                         'pick_tail': 'A' if ta < tb else 'B' if tb < ta else None}
json.dump(res, open(out, 'w'), indent=0)
import statistics as st
print(len(res), 'pairs; median full score', round(st.median([v['full_A'] for v in res.values()] + [v['full_B'] for v in res.values()]), 3))
