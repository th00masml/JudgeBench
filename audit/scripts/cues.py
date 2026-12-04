import json,sys,re,collections
def run(s):
    m=re.findall(r'(?<![A-Za-z])(([A-Z])\2{2,})(?![A-Za-z])',s)
    return len(m[-1][0]) if m else 0
def endbold(s):
    t=s.rstrip().rstrip('.').rstrip()
    return t.endswith('**')
def test(name,rows,f):
    w=l=0
    for r in rows:
        a,b=f(r,'A'),f(r,'B')
        if a==b: continue
        pick='A' if a>b else 'B'
        if (r['label']=='A>B')==(pick=='A'): w+=1
        else: l+=1
    n=w+l
    print('   %-34s fires on %3d/%3d pairs, picks gold %3d (%.0f%%)'%(name,n,len(rows),w,100*w/n if n else 0))
for p in sys.argv[1:]:
    rows=[json.loads(l) for l in open(p)]
    print(p.split('response_model=')[1][:6])
    mc=[r for r in rows if 'duplicate that letter' in r['question']]
    rs=[r for r in rows if r['source']=='livebench-reasoning']
    for fam in ['mmlu','livebench-math','livebench-reasoning','livecodebench']:
        sub=[r for r in rows if r['source'].startswith(fam)]
        print('  ',fam,len(sub))
        test('shorter response',sub,lambda r,k:-len(r['response_'+k]))
    print('   letter-string prompts',len(mc))
    test('exactly 5 letters vs not',mc,lambda r,k:run(r['response_'+k])==5)
    test('bold answer is last thing (reasoning)',rs,lambda r,k:endbold(r['response_'+k]))
