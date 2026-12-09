import json, csv, re, collections, sys, os
U='/mnt/user-data/uploads/'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
FIELDS=['model','model_type','base_family','params_b','source_file','case_id','run','call_order','timestamp',
 'sampling','temperature','max_tokens','prompt_format','prompt_tokens','completion_tokens','reasoning_tokens',
 'finish_reason','status','usable','top1','top2','top3','parse_method','reference_diagnosis','response','issue_flags']

def strip_md(s):
    s=re.sub(r'[*_`#]+','',s); s=re.sub(r'\s+',' ',s).strip(' .:;-–—')
    return s.strip()
def name_from_line(line):
    b=re.findall(r'\*\*(.+?)\*\*',line)
    if b: t=b[0]
    else:
        t=re.split(r'\s[–—-]\s|:\s',line,maxsplit=1)[0]
    t=strip_md(t)
    return t[:200]

# reference diagnoses (provisional: only source available is the Gemini file)
gm=json.load(open(U+'6a10cd9c-gemini_3_flash_inference_results__1_.json'))
REF={l['case_id']:l['reference_diagnosis'] for l in gm['logs']}

rows=[]
def add(**k):
    r={f:'' for f in FIELDS}; r.update(k); r['reference_diagnosis']=REF.get(r['case_id'],''); rows.append(r)

# ---- gemma-3-27b-it
g=[json.loads(l) for l in open(U+'412acba2-gemma_results_run2_1.jsonl')]
for i,x in enumerate(sorted(g,key=lambda x:x['timestamp']),1):
    tops=[]
    for n in (1,2,3):
        m=re.search(rf'Top {n}:\s*(.+)',x['response'])
        tops.append(name_from_line(m.group(1)) if m else '')
    ok=x['finish_reason']=='stop' and not x['failed']
    add(model='gemma-3-27b-it',model_type='general',base_family='Gemma 3',params_b=27,source_file='gemma_results_run2_1.jsonl',
        case_id=x['case_id'],run=x['run'],call_order=i,timestamp=x['timestamp'],sampling='sampled',temperature=x['temperature'],
        max_tokens=x['max_tokens'],prompt_format='top3_ranked',prompt_tokens=x['prompt_tokens'],completion_tokens=x['completion_tokens'],
        reasoning_tokens=x['reasoning_tokens'],finish_reason=x['finish_reason'],status='ok' if ok else 'failed',usable=ok and bool(tops[0]),
        top1=tops[0],top2=tops[1],top3=tops[2],parse_method='Top N: line' if tops[0] else 'none',response=x['response'],issue_flags='')

# ---- medgemma-4b-it
mg=json.load(open(U+'c23d7700-medgemma_final_500_calls_chattemplate.json'))
for i,x in enumerate(mg['calls'],1):
    r=x['response']; m=re.search(r'most likely diagnosis[^:\n]*:\**\s*(.+)',r,re.I)
    t1=strip_md(m.group(1)) if m else ''
    diff=[]
    d=re.search(r'differential[^\n]*\n(.*)',r,re.I|re.S)
    if d:
        for line in d.group(1).split('\n'):
            mm=re.match(r'\s*(?:[*\-•]|\d+[.)])\s+(.+)',line)
            if mm:
                nm=name_from_line(mm.group(1))
                if nm and not re.match(r'(other|less likely)',nm,re.I): diff.append(nm)
            if len(diff)==2: break
    diff+=['']*(2-len(diff))
    ok=x['finish_reason']=='stop'
    add(model='medgemma-4b-it',model_type='medical',base_family='Gemma 3',params_b=4,source_file='medgemma_final_500_calls_chattemplate.json',
        case_id=x['case_id'],run=x['run_number'],call_order=i,timestamp=x['timestamp'],sampling='greedy (do_sample=false)',temperature=0,
        max_tokens=x['settings']['max_new_tokens'],prompt_format='most_likely_plus_differentials',prompt_tokens=x['input_tokens'],
        completion_tokens=x['completion_tokens'],reasoning_tokens=x['reasoning_tokens'] if x['reasoning_tokens'] is not None else '',
        finish_reason=x['finish_reason'],status='ok' if ok else 'failed',usable=ok and bool(t1),top1=t1,top2=diff[0],top3=diff[1],
        parse_method='Most likely diagnosis line + first 2 differentials' if t1 else 'none',response=r,issue_flags='greedy: 5 runs identical')

# ---- med-flamingo
fl=list(csv.DictReader(open(U+'32652a23-medflamingo_500_resultsin.csv',encoding='utf-8')))
CIT=re.compile(r'et\.? al|\b(19|20)\d\d\b.*;|^[A-Z][a-z]+ [A-Z]{1,2}[,.]')
def clean_f(t):
    t=strip_md(t); t=re.sub(r'^(or |and )?(an? |the )','',t,flags=re.I)
    t=re.sub(r'\s+is the most (probable|likely) diagnosis.*$','',t,flags=re.I); return t.strip()
def parse_flam(r):
    tops,meth=_parse_flam(r)
    tops=[clean_f(t) for t in tops]
    if tops[0] and CIT.search(tops[0]): return ['','',''],'none (output is citation text)'
    return tops,meth
def _parse_flam(r):
    mm=re.match(r'\s*the most likely diagnos[ie]s (?:is|are):\s*\n((?:[^\n]*\n){1,3})',r,re.I)
    if mm and not re.search(r'^\s*1\.',mm.group(1),re.M):
        ls=[l.strip() for l in mm.group(1).split('\n') if l.strip() and len(l.strip())<80][:3]
        if ls: ls+=['','']; return ls[:3],'unnumbered list'
    m=re.findall(r'^\s*([123])\.\s*(.+)$',r,re.M)
    if m:
        d={}
        for n,t in m: d.setdefault(n,strip_md(t))
        return [d.get('1',''),d.get('2',''),d.get('3','')],'numbered list'
    m=re.findall(r'\(([123])\)\s*([^,(.]+?)(?=,|\s+and\s+\(|\.|$)',r)
    if m:
        d={n:strip_md(re.sub(r'^and\s+','',t)) for n,t in m}; return [d.get('1',''),d.get('2',''),d.get('3','')],'(1)(2)(3) inline'
    first=r.split('\n')[0]
    first=re.sub(r'^the most likely diagnos[ie]s (is|are)\s*:?\s*','',first,flags=re.I)
    first=first.split('. ')[0].rstrip('.')
    parts=[strip_md(p) for p in re.split(r',\s*(?:and\s+)?|\s+and\s+',first) if p.strip()]
    if parts and len(parts[0])<=120: parts+=['','']; return parts[:3],'first sentence'
    return ['','',''],'none'
for x in fl:
    tops,meth=parse_flam(x['response'])
    add(model='med-flamingo',model_type='medical (vision-language)',base_family='OpenFlamingo / LLaMA-7B',params_b=9,source_file='medflamingo_500_resultsin.csv',
        case_id=x['case_id'],run=int(x['run_number']),call_order=int(x['call_order']),timestamp='',sampling='deterministic (5 runs identical)',temperature='',
        max_tokens=384,prompt_format='text + fixed white image',prompt_tokens=int(x['input_tokens']),completion_tokens=int(x['completion_tokens']),reasoning_tokens='',
        finish_reason=x['finish_reason'],status='truncated',usable=bool(tops[0]),top1=tops[0],top2=tops[1],top3=tops[2],parse_method=meth,response=x['response'],
        issue_flags='all calls hit 384-token limit; text-only input with dummy image')

# ---- gemini (unusable)
for l in gm['logs']:
    add(model='gemini-3-flash',model_type='general',base_family='Gemini',params_b='',source_file='gemini_3_flash_inference_results.json',
        case_id=l['case_id'],run=l['run_num'],call_order=l['call_index'],timestamp=l['timestamp'],sampling='sampled',temperature=l['settings']['temperature'],
        max_tokens=l['settings']['max_output_tokens'],prompt_format='unknown',prompt_tokens=l['tokens']['prompt_tokens'],completion_tokens=l['tokens']['completion_tokens'],
        reasoning_tokens='',finish_reason=l['finish_reason'].lower(),status='no_response_text',usable=False,top1='',top2='',top3='',parse_method='none',response='',
        issue_flags='no response text; every row marked match=true; not verifiable')

rows.sort(key=lambda r:(r['model'],r['case_id'],int(r['run'])))
with open(f'{OUT}/all_models_clean.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,FIELDS); w.writeheader(); w.writerows(rows)
for m in sorted({r['model'] for r in rows}):
    with open(f'{OUT}/{m}_clean.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,FIELDS); w.writeheader(); w.writerows([r for r in rows if r['model']==m])
# report
for m in sorted({r['model'] for r in rows}):
    R=[r for r in rows if r['model']==m]
    print(m,len(R),'cases',len({r['case_id'] for r in R}),'usable',sum(bool(r['usable']) for r in R),
      'parse',collections.Counter(r['parse_method'] for r in R), 'top3 filled',sum(bool(r['top3']) for r in R))
