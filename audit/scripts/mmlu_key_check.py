"""Score every MMLU-Pro pair against the MMLU-Pro answer key.
usage: mmlu_key_check.py DATA.jsonl KEY.json
KEY.json maps sha1(question + option A, without whitespace)[:10] -> answer letter, taken from the
Hugging Face dataset TIGER-Lab/MMLU-Pro. The answer of a response is its last run of 4+ equal letters;
'?' means no such run. A valid pair scores winner 1, loser 0."""
import json, sys, re, hashlib, collections
key = json.load(open(sys.argv[2]))
def ans(t):
    m = re.findall(r'(?<![A-Za-z])([A-J])\1{3,}(?![A-Za-z])', t)
    return m[-1] if m else None
c = collections.Counter(); odd = []
for l in open(sys.argv[1]):
    r = json.loads(l)
    if not r['source'].startswith('mmlu'): continue
    q = r['question']; i = q.find('\n(A) '); j = q.find('\n(B) ', i)
    gt = key[hashlib.sha1(re.sub(r'\s+', '', q[:i] + q[i + 5:j]).encode()).hexdigest()[:10]]
    w, lo = ('A', 'B') if r['label'] == 'A>B' else ('B', 'A')
    a = [ans(r['response_' + x]) for x in (w, lo)]
    s = '/'.join('?' if x is None else str(int(x == gt)) for x in a); c[s] += 1
    if s != '1/0': odd.append('  %s %s key=%s winner=%s loser=%s' % (r['pair_id'][:8], s, gt, *a))
print(sum(c.values()), 'pairs, winner/loser:', dict(sorted(c.items())))
print('\n'.join(odd))
