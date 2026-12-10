"""Shared helpers for the rater-scoring pipeline (standard library only)."""
import csv, json, os, re, math, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA = os.path.join(ROOT, '03_Data')
OUT = os.path.join(ROOT, '04_Results', 'Rater_Scoring')

GEMMA_FILE = os.path.join(DATA, 'gemma_3_27b_results_run2.jsonl')              # Gemma 3 27B, 100 cases x 5 runs
MEDGEMMA_FINAL = os.path.join(DATA, 'medgemma_final_500_calls_chattemplate (1).csv')  # MedGemma 4B used in the poster
MEDGEMMA_FIRST = os.path.join(DATA, 'medgemma_4b_first_run_246.csv')            # earlier MedGemma run (calibration + error analysis)
MASTER = os.path.join(DATA, 'harder_cases_master.csv')

G, M = 'gemma-3-27b-it', 'medgemma-4b-it'


def master():
    rows = csv.DictReader(open(MASTER, encoding='utf-8-sig'))
    return {r['case_id']: r for r in rows if r['variant'] == 'original'}


def load_gemma():
    return [dict(model=G, case_id=x['case_id'], run=int(x['run']), response=x['response'])
            for x in map(json.loads, open(GEMMA_FILE))]


def load_medgemma(path):
    return [dict(model=M, case_id=r['case_id'], run=int(r['run_number']), response=r['response'])
            for r in csv.DictReader(open(path, encoding='utf-8-sig'))]


def _clean(s):
    s = re.sub(r'\*+', '', s).strip()
    s = re.split(r'\s+[–—-]\s+|:\s|\.\s', s)[0]
    return s.strip(' :.*–—-')


def extract_top3(response):
    """Top-3 diagnoses from either answer format.
    Format 1 (Gemma prompt): 'Top 1: ... Top 2: ... Top 3: ...'
    Format 2 (MedGemma prompt): 'Most likely diagnosis: X' + bulleted 'Other possible differential diagnoses'."""
    dx = []
    if re.search(r'Top\s*1\s*:', response):
        for k in (1, 2, 3):
            m = re.search(rf'Top\s*{k}\s*:\s*(.+)', response)
            dx.append(_clean(m.group(1)) if m else '')
        return dx
    m = re.search(r'Most likely diagnosis:?\**:?\s*(.+)', response, re.I)
    dx.append(_clean(m.group(1)) if m else '')
    part = re.split(r'differential diagnos[ie]s:?', response, flags=re.I)
    if len(part) > 1:
        bullets = re.findall(r'^\s*[\*\-\d\.]+\s+\*\*(.+?)\*\*', part[1], re.M)
        if not bullets:  # plain (non-bold) bullet list
            bullets = re.findall(r'^\s*[\*\-]\s+(.+)', part[1], re.M)
        for b in bullets[:2]:
            dx.append(_clean(b))
    return (dx + ['', '', ''])[:3]


def norm(s):
    s = s.lower().replace('’', "'").replace("'s", '')
    return re.sub(r'[^a-z0-9 ]', '', re.sub(r'\(.*?\)', '', s)).strip()


def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[c] * cb[c] for c in set(a) | set(b)) / n / n
    return po, (1.0 if pe == 1 else (po - pe) / (1 - pe))


def mcnemar_exact(b, c):
    n = b + c
    if n == 0: return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def write_csv(path, rows, fields=None):
    fields = fields or list(rows[0].keys())
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
