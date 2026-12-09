"""Diagnosis scoring: automatic token match + case-specific rules reviewed by hand.
Labels: M = Match, P = Partial (broader category / closely related), X = Miss.
PRELIMINARY: replaces rater scores only until the team's blinded ratings exist."""
import re, unicodedata
QUAL={'primary','acute','chronic','left','right','bilateral','likely','possible','probable','the','of','a','an',
      'with','and','due','to','in','disease','syndrome','disorder','type','severe','specifically','stage',
      'escherichia','induced','e','coli','non','bacterial'}
def norm(s):
    s=s.replace('’',"'").replace('‘',"'")
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=re.sub(r"'s\b",'',s); s=re.sub(r'(?<=[a-z])-(?=[a-z])','',s)   # possessives; post-traumatic -> posttraumatic
    s=re.sub(r'[^a-z0-9 ]',' ',s); return re.sub(r'\s+',' ',s).strip()
def keytoks(s): return {t for t in norm(s).split() if t not in QUAL}
# case-specific rules (regex on normalized prediction) from manual review, using the team's calibrated rubric
RULES={
 'HC019':[(r'papillary (thyroid )?(carcinoma|cancer)','M'),(r'^thyroid (cancer|carcinoma)','P')],
 'HC030':[(r'tracheobronchial (rupture|injury|tear)','M')],
 'HC034':[(r'chronic hepatitis b','P')],
 'HC046':[(r'chronic lymphocytic','M'),(r'^lymphocytic leukemia','P')],
 'HC055':[(r'pes anserin','M')],
 'HC078':[(r'femoral (artery )?pseudoaneurysm','M')],
 'HC067':[(r'^(cavernous|cerebral venous|(dural )?venous sinus) (sinus )?thrombosis','M')],
 'HC080':[(r'torsion|ectopic','X'),(r'corpus luteum cyst or|or a follicular','P'),(r'corpus luteum','M'),(r'ovarian cyst','P')],
 'HC001':[(r'peripheral arter',  'P')],
 'HC004':[(r'^hypothyroid',      'P')],
 'HC009':[(r'rotator cuff (tear|impingement|tendin)|impingement.*rotator cuff','P')],
 'HC010':[(r'^anemia',           'X'),(r'chronic kidney (disease|failure)|\bckd\b','M')],
 'HC011':[(r'^acute cholecystitis|^cholecystitis','P')],
 'HC016':[(r'autosomal dominant|adpkd','M'),(r'^polycystic kidney','P')],
 'HC020':[(r'trichomon',         'M')],
 'HC026':[(r'temporomandibular joint (tmj )?(disorder|dysfunction)|\btmd\b|\btmj (disorder|dysfunction)','M'),(r'temporomandibular','P')],
 'HC027':[(r'primary biliary (cholangitis|cirrhosis)','M')],
 'HC031':[(r'tamponade',         'M')],
 'HC033':[(r'myxoma',            'M')],
 'HC041':[(r'chronic prostatitis|cp cpps|chronic pelvic pain','M'),(r'^prostatitis','P')],
 'HC052':[(r'bull?ous pemphigoid','M')],
 'HC054':[(r'minimal change','M'),(r'^nephrotic','P')],
 'HC060':[(r'(multiple endocrine neoplasia|\bmen\b)( type)? ?(2a|iia)\b','M'),(r'multiple endocrine neoplasia|\bmen ?[12]','P'),(r'pheochromocytoma|medullary thyroid','P')],
 'HC071':[(r'transplant\w* (related )?osteoporo|post ?transplant\w* osteoporo','M'),(r'osteoporo','P')],
 'HC073':[(r'alpha ?thalass','M'),(r'thalass','P')],
 'HC081':[(r'^hereditary|^idiopathic|^allergic','X'),(r'(ace|drug|inhibitor).*angioedema','M'),(r'^angioedema','P')],
 'HC095':[(r'hemolytic uremic|\bhus\b','M')],
 'HC098':[(r'emphysematous',     'M'),(r'cholecystitis','P')],
 'HC099':[(r'^rheumatoid|secondary sjogren','X'),(r'sjogren','M')],
}
CITATION=re.compile(r'available at|https?:|www\.|et al|accessed',re.I)
def score(case,ref,pred):
    if not pred or CITATION.search(pred): return 'X'
    p=norm(pred)
    for pat,lab in RULES.get(case,[]):
        if re.search(pat,p): return lab
    r=keytoks(ref); R=norm(ref).split(); P=p.split()
    for a_,b_ in (('acute','chronic'),('chronic','acute'),('primary','secondary')):
        if a_ in R and b_ in P and a_ not in P: return 'X'   # acute vs chronic, primary vs secondary = different disease
    if r and r<=set(P): return 'M'
    ref_ns=''.join(R)                                   # reference without spaces
    for i_ in range(len(P)):                            # match only whole consecutive prediction tokens
        acc=''
        for t_ in P[i_:]:
            acc+=t_
            if acc==ref_ns: return 'M'
            if len(acc)>=len(ref_ns): break
    return 'X'

# ---- "same diagnosis" key for consistency across runs: ignores wording, parentheses and trailing qualifiers
SAME_ACROSS_RUNS = {"HC009", "HC024", "HC032", "HC064", "HC081", "HC096"}   # wording variants judged by hand to be one diagnosis
def answer_key(case, pred):
    if case in SAME_ACROSS_RUNS: return case
    core = re.sub(r'\(.*?\)', '', pred).split(' with ')[0]
    return frozenset(keytoks(core))
