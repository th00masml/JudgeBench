import json,sys,re,collections
def norm(x): return re.sub(r'[\s\.\,\$\\]+',' ',x.lower()).strip(' .:*`')
def letters(s):
    m=re.findall(r'(?<![A-Za-z])([A-Z])\1{2,}(?![A-Za-z])',s)
    return m[-1] if m else None
def bold(s):
    m=[x for x in re.findall(r'\*{2,3}([^*\n]{1,60}?)\*{2,3}',s) if norm(x)]
    return norm(m[-1]) if m else None
def boxed(s):
    i=s.rfind('\\boxed{')
    if i<0: return None
    j=i+7;d=1
    while j<len(s) and d: d+= (s[j]=='{')-(s[j]=='}'); j+=1
    return re.sub(r'\s+','',s[i+7:j-1])
def ans(r,k):
    s=r['response_'+k]; q=r['question']; src=r['source']
    if src.startswith('mmlu') or 'duplicate that letter' in q: return letters(s)
    if src=='livebench-reasoning': return bold(s)
    if src=='livebench-math': return boxed(s) or bold(s)
    return None
for p in sys.argv[1:]:
    rows=[json.loads(l) for l in open(p)]
    tag=p.split('response_model=')[1][:6]
    c=collections.Counter(); same=[]
    for r in rows:
        fam='mmlu' if r['source'].startswith('mmlu') else r['source']
        if fam=='livecodebench': continue
        a,b=ans(r,'A'),ans(r,'B')
        c[fam,'n']+=1
        if a is None or b is None: c[fam,'unparsed']+=1
        elif a==b: c[fam,'same']+=1; same.append((r['pair_id'][:8],fam,r['label'],a))
    print(tag,{f:(c[f,'n'],'unparsed',c[f,'unparsed'],'same',c[f,'same']) for f in ['mmlu','livebench-reasoning','livebench-math']})
    for s in same: print('   ',s)
