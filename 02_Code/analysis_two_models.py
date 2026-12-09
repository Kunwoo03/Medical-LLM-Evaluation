"""VTURCS poster analysis: Medical LLM team, authentic data only.
Models: Gemma 3 27B (general) vs MedGemma 4B (medical). Gemini 3 Flash (no response text)
and Med-Flamingo (image model, every answer truncated) are excluded.

PRELIMINARY: accuracy uses match.py (automatic matching + hand-reviewed rules),
not the team's blinded rater scores.

Usage: RAW_DIR=raw/ python analysis_two_models.py all_models_clean.csv out_dir
"""
import sys, os, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import binomtest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from match import score, answer_key

SRC = sys.argv[1] if len(sys.argv) > 1 else "all_models_clean.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
RAW = os.environ.get("RAW_DIR", ".")
FIG, RES = os.path.join(OUT, "figures"), os.path.join(OUT, "results")
os.makedirs(FIG, exist_ok=True); os.makedirs(RES, exist_ok=True)
rng = np.random.default_rng(2026)

# ---------------- style ----------------
SURF, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984", "#e6e4df"
MODELS = ["gemma-3-27b-it", "medgemma-4b-it"]
SHORT = {"gemma-3-27b-it": "Gemma 3 27B (general)", "medgemma-4b-it": "MedGemma 4B (medical)"}
COLOR = {"gemma-3-27b-it": "#2a78d6", "medgemma-4b-it": "#eb6834"}
OUTC = {"M": "#1c5cab", "P": "#86b6ef", "X": "#e4e2dc"}
GOOD, MID, BAD = "#1c5cab", "#c9c7bf", "#d95926"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.titlesize": 20, "axes.titleweight": "bold", "axes.titlecolor": INK,
    "axes.titlelocation": "left", "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})
def save(fig, name):
    fig.savefig(f"{FIG}/{name}.png", dpi=300, bbox_inches="tight"); fig.savefig(f"{FIG}/{name}.svg", bbox_inches="tight"); plt.close(fig)
def subtitle(ax, text): ax.text(0, 1.02, text, transform=ax.transAxes, color=INK2, fontsize=13, va="bottom")
def note(fig, text): fig.text(0.01, -0.02, text, color=MUTED, fontsize=11, ha="left", va="top")
NOTE = "Preliminary scoring: automatic match + hand-reviewed rules. Gemma = 5 sampled runs per case (temp 0.7); MedGemma = greedy decoding (same answer in all 5 runs)."

# ---------------- specialty tags (from the reference diagnosis) ----------------
SPEC = {
 "Cardiovascular": "001 003 013 017 031 033 048 063 068 078 094",
 "Neurology": "006 023 024 039 051 053 057 067 082 084 089 092 096",
 "Psychiatry": "015 029 032 035 042 058 064 065 076 087",
 "Oncology & blood": "019 037 044 046 047 049 050 059 070 073 074 088 090 091 093 097 100",
 "GI & liver": "005 011 027 034 036 040 043 066 083 098",
 "Kidney, endocrine & GU": "002 004 007 010 016 022 041 054 060 095",
 "Infection & lung": "008 012 020 021 028 030 038 056 061 069 079",
 "MSK, skin, eye & other": "009 014 018 025 026 045 052 055 062 071 072 075 077 080 081 085 086 099"}
SHORTSPEC = {"Cardiovascular": "Cardio-\nvascular", "Neurology": "Neurology", "Psychiatry": "Psychiatry", "Oncology & blood": "Oncology\n& blood",
 "GI & liver": "GI &\nliver", "Kidney, endocrine & GU": "Kidney,\nendocrine & GU", "Infection & lung": "Infection\n& lung", "MSK, skin, eye & other": "MSK, skin,\neye & other"}
SPEC_OF = {f"HC{n}": s for s, ns in SPEC.items() for n in ns.split()}
ORDER = list(SPEC)

# ---------------- load, keep only authentic models, score ----------------
df = pd.read_csv(SRC, dtype=str, keep_default_na=False)
df = df[df.model.isin(MODELS)].copy()
df["run"] = df["run"].astype(int)
for k in ("1", "2", "3"):
    df[f"s{k}"] = [score(c, r, p) for c, r, p in zip(df.case_id, df.reference_diagnosis, df[f"top{k}"])]
df["top1_strict"] = df.s1 == "M"
df["top1_lenient"] = df.s1.isin(["M", "P"])
df["top3_correct"] = (df[["s1", "s2", "s3"]] == "M").any(axis=1)
df["rank"] = np.select([df.s1 == "M", df.s2 == "M", df.s3 == "M"], [1, 2, 3], 0)
df["rr"] = np.select([df["rank"] == 1, df["rank"] == 2, df["rank"] == 3], [1, 1/2, 1/3], 0)
df["specialty"] = df.case_id.map(SPEC_OF)
df["disclaimer"] = df.response.str.contains(r"disclaimer|not a substitute|medical advice|educational purposes|informational purposes", case=False)
df.to_csv(f"{RES}/scored_responses_two_models.csv", index=False)

case = df.groupby(["model", "case_id"]).agg(top1=("top1_strict", "mean"), top1_len=("top1_lenient", "mean"),
        top3=("top3_correct", "mean"), mrr=("rr", "mean"), specialty=("specialty", "first")).reset_index()
case.to_csv(f"{RES}/case_level_two_models.csv", index=False)
def boot(v, B=5000):
    v = np.asarray(v, float); idx = rng.integers(0, len(v), (B, len(v))); m = v[idx].mean(1)
    return v.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)

# ---------------- Fig 1: accuracy ----------------
metrics = [("top1", "Top-1\n(exact)"), ("top1_len", "Top-1\n(exact or close)"), ("top3", "Correct answer\nin top 3")]
acc = pd.DataFrame([(m, k, *boot(case[case.model == m][k])) for m in MODELS for k, _ in metrics],
                   columns=["model", "metric", "estimate", "ci_low", "ci_high"])
acc.to_csv(f"{RES}/accuracy_two_models.csv", index=False)
fig, ax = plt.subplots(figsize=(11, 6.5)); w = 0.36
for i, m in enumerate(MODELS):
    for j, (k, _) in enumerate(metrics):
        r = acc[(acc.model == m) & (acc.metric == k)].iloc[0]; x = j + (i - 0.5) * w
        ax.bar(x, r.estimate * 100, w - 0.04, color=COLOR[m], label=SHORT[m] if j == 0 else None)
        ax.errorbar(x, r.estimate * 100, yerr=[[100 * (r.estimate - r.ci_low)], [100 * (r.ci_high - r.estimate)]], color=INK2, capsize=5, lw=1.5)
        ax.text(x, r.ci_high * 100 + 1.5, f"{r.estimate*100:.0f}%", ha="center", color=INK, fontsize=16, fontweight="bold")
ax.set_xticks(range(3)); ax.set_xticklabels([l for _, l in metrics]); ax.set_ylim(0, 100)
ax.set_ylabel("Cases diagnosed correctly (%)"); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_title("The larger general model diagnoses more cases correctly", pad=34)
subtitle(ax, "100 hard clinical cases · error bars = 95% bootstrap confidence interval")
ax.legend(ncol=2, loc="upper left", fontsize=14); note(fig, NOTE); save(fig, "fig1_accuracy")

# ---------------- Fig 2: head-to-head ----------------
g = case[case.model == MODELS[0]].set_index("case_id").top1 >= 0.5
mg = case[case.model == MODELS[1]].set_index("case_id").top1 >= 0.5
both, only_g, only_m, neither = int((g & mg).sum()), int((g & ~mg).sum()), int((~g & mg).sum()), int((~g & ~mg).sum())
p_mcn = binomtest(only_g, only_g + only_m, 0.5).pvalue
fig, ax = plt.subplots(figsize=(8, 7.3))
cells = [[(both, "Both right", "#5a5955"), (only_m, "Only MedGemma right", COLOR[MODELS[1]])],
         [(only_g, "Only Gemma right", COLOR[MODELS[0]]), (neither, "Both wrong", OUTC["X"])]]
for i in range(2):
    for j in range(2):
        v, lab, col = cells[i][j]; tc = INK if col == OUTC["X"] else "#fcfcfb"
        ax.add_patch(plt.Rectangle((j + 0.02, 1 - i + 0.02), 0.96, 0.96, color=col))
        ax.text(j + 0.5, 1 - i + 0.58, str(v), ha="center", va="center", fontsize=48, fontweight="bold", color=tc)
        ax.text(j + 0.5, 1 - i + 0.25, lab, ha="center", va="center", fontsize=15, color=tc)
ax.set_xlim(0, 2); ax.set_ylim(0, 2); ax.axis("off"); ax.set_aspect("equal")
ax.set_title("Same 100 cases, head to head", pad=34)
subtitle(ax, f"Top-1 exact · McNemar exact test on the {only_g + only_m} cases where they disagree: p = {p_mcn:.4f}")
save(fig, "fig2_head_to_head")

# ---------------- Fig 3: where the right answer sits in the ranked list ----------------
rk = df.groupby("model")["rank"].value_counts(normalize=True).unstack().reindex(MODELS).fillna(0) * 100
segs = [(1, "Ranked 1st", OUTC["M"]), (2, "Ranked 2nd", "#5598e7"), (3, "Ranked 3rd", OUTC["P"]), (0, "Not in top 3", OUTC["X"])]
fig, ax = plt.subplots(figsize=(12, 4.6))
for i, m in enumerate(MODELS):
    left = 0
    for key, lab, col in segs:
        v = rk.loc[m].get(key, 0)
        ax.barh(i, v, left=left, color=col, height=0.6, ec=SURF, lw=2, label=lab if i == 0 else None)
        if v >= 6: ax.text(left + v / 2, i, f"{v:.0f}%", ha="center", va="center", fontsize=15, fontweight="bold", color="#fcfcfb" if key in (1, 2) else INK)
        left += v
ax.set_yticks([0, 1]); ax.set_yticklabels([SHORT[m].replace(" (", "\n(") for m in MODELS]); ax.invert_yaxis()
ax.set_xlim(0, 100); ax.set_xlabel("Share of responses (%)")
ax.set_title(f"MedGemma leaves the right diagnosis out of its top 3 in {rk.loc[MODELS[1]].get(0,0):.0f}% of responses", pad=34)
subtitle(ax, "Position of the reference diagnosis in each response's top 3")
ax.legend(ncol=4, loc="upper left", bbox_to_anchor=(0, -0.28), fontsize=13); save(fig, "fig3_rank")

# ---------------- Fig 4: consistency (Gemma only: the only model that sampled) ----------------
gd = df[df.model == MODELS[0]].copy(); gd["akey"] = [answer_key(c, p) for c, p in zip(gd.case_id, gd.top1)]
gc = gd.groupby("case_id").agg(k=("top1_strict", "sum"), kl=("top1_lenient", "sum"), nd=("akey", "nunique"))
st, un = gc[gc.nd == 1], gc[gc.nd > 1]
def segs_for(x):  # every case falls in exactly one segment
    return [("Right every time", int((x.k == 5).sum()), GOOD), ("Close every time", int(((x.k == 0) & (x.kl == 5)).sum()), "#86b6ef"),
            ("Right sometimes", int(((x.k > 0) & (x.k < 5)).sum()), MID), ("Wrong every time", int(((x.k == 0) & (x.kl < 5)).sum()), BAD)]
assert sum(v for _, v, _ in segs_for(st)) == len(st) and sum(v for _, v, _ in segs_for(un)) == len(un)
bars = [("Same diagnosis\nall 5 runs", segs_for(st)), ("Diagnosis changed\nbetween runs", segs_for(un))]
fig, ax = plt.subplots(figsize=(12, 5.2)); seen = set()
for i, (lab, sg) in enumerate(bars):
    left = 0
    for name, v, col in sg:
        ax.barh(i, v, left=left, color=col, height=0.6, ec=SURF, lw=2, label=None if name in seen else name); seen.add(name)
        if v >= 3: ax.text(left + v / 2, i, str(v), ha="center", va="center", fontsize=20, fontweight="bold", color=INK if col in (MID, "#86b6ef") else "#fcfcfb")
        left += v
    ax.text(left + 1.5, i, f"{left} cases", va="center", fontsize=14, color=INK2)
ax.set_yticks([0, 1]); ax.set_yticklabels([b[0] for b in bars]); ax.invert_yaxis()
ax.set_xlim(0, 100); ax.set_xticks([]); [ax.spines[k].set_visible(False) for k in ("bottom", "left")]; ax.tick_params(length=0)
st_wrong = int(((st.k == 0) & (st.kl < 5)).sum()); st_close = int(((st.k == 0) & (st.kl == 5)).sum())
ax.set_title("Consistency is not correctness", pad=34)
subtitle(ax, f"Gemma 3 27B, 5 sampled runs per case · {st_wrong} of {len(st)} stable cases repeat the same wrong diagnosis, {st_close} the same close-but-inexact one")
ax.legend(ncol=4, loc="upper left", bbox_to_anchor=(0, -0.02), fontsize=13); save(fig, "fig4_consistency")

# ---------------- Fig 5: case map ----------------
best = case.groupby("case_id").top1.mean()
cols = sorted(best.index, key=lambda c: (ORDER.index(SPEC_OF[c]), -best[c], c))
def cell(m, c):
    r = df[(df.model == m) & (df.case_id == c)]
    return "M" if r.top1_strict.mean() >= 0.5 else ("P" if r.top1_lenient.mean() >= 0.5 else "X")
fig, ax = plt.subplots(figsize=(20, 3.6))
for i, m in enumerate(MODELS):
    for j, c in enumerate(cols):
        ax.add_patch(plt.Rectangle((j + 0.06, 1 - i + 0.06), 0.88, 0.88, color=OUTC[cell(m, c)], lw=0))
ax.set_xlim(0, 100); ax.set_ylim(-1.1, 2); ax.set_yticks([1.5, 0.5]); ax.set_yticklabels([SHORT[m].split(" (")[0] for m in MODELS])
ax.set_xticks([]); [ax.spines[s].set_visible(False) for s in ax.spines]; ax.tick_params(length=0)
pos = 0
for s in ORDER:
    n = sum(SPEC_OF[c] == s for c in cols)
    ax.text(pos + n / 2, -0.12, SHORTSPEC[s], ha="center", va="top", fontsize=12, color=INK2)
    if pos: ax.axvline(pos, color=SURF, lw=5)
    pos += n
ax.set_title("Case by case: where each model succeeds and fails", pad=34)
subtitle(ax, "Each square is one case (majority of 5 runs), grouped by specialty")
ax.legend([plt.Rectangle((0, 0), 1, 1, color=OUTC[k]) for k in "MPX"], ["Exact match", "Close (broader or related)", "Miss"],
          ncol=3, loc="lower right", bbox_to_anchor=(1, 1.0), fontsize=13)
save(fig, "fig5_case_map")

# ---------------- Fig 6: specialty ----------------
sp = case.groupby(["specialty", "model"]).top1.mean().unstack()[MODELS].reindex(ORDER)
nsp = case[case.model == MODELS[0]].groupby("specialty").size().reindex(ORDER)
fig, ax = plt.subplots(figsize=(12, 7)); y = np.arange(len(ORDER))[::-1]
for yi, s in zip(y, ORDER):
    ax.plot(sp.loc[s] * 100, [yi, yi], color=GRID, lw=3, zorder=1)
for k, m in enumerate(MODELS):
    ax.scatter(sp[m] * 100, y + (0.5 - k) * 0.22, s=200, color=COLOR[m], ec=SURF, lw=2, zorder=3, label=SHORT[m])
for yi, s in zip(y, ORDER):
    d = (sp.loc[s, MODELS[0]] - sp.loc[s, MODELS[1]]) * 100
    ax.text(103, yi, f"{d:+.0f} pts", va="center", fontsize=13, color=INK2)
ax.set_yticks(y); ax.set_yticklabels([f"{s} (n={nsp[s]})" for s in ORDER])
ax.set_xlim(-2, 112); ax.set_xticks(range(0, 101, 20)); ax.set_xlabel("Top-1 exact accuracy (%)"); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_title("Accuracy by specialty", pad=34); subtitle(ax, "Gemma minus MedGemma at right · groups of 10–18 cases: patterns, not proof")
ax.legend(ncol=2, loc="lower left", bbox_to_anchor=(0, -0.22), fontsize=14); save(fig, "fig6_specialty")

# ---------------- Fig 7: how they answer (three separate panels, one axis each) ----------------
lat = {}
try:
    g_raw = [json.loads(l) for l in open(os.path.join(RAW, "gemma_results_run2_1.jsonl"))]
    lat[MODELS[0]] = float(np.median([x["elapsed_seconds"] for x in g_raw]))
    mg_raw = json.load(open(os.path.join(RAW, "medgemma_final_500_calls_chattemplate.json")))["calls"]
    lat[MODELS[1]] = float(np.median([float(x["inference_time_seconds"]) for x in mg_raw]))
except Exception as e:
    print("latency skipped:", e)
toks = df.groupby("model").completion_tokens.apply(lambda s: pd.to_numeric(s).median())
disc = df.groupby("model").disclaimer.mean() * 100
panels = [("Includes a safety disclaimer", disc, "{:.0f}%", 100), ("Median response length", toks, "{:.0f} tokens", None)]
if lat: panels.append(("Median time per call", pd.Series(lat), "{:.1f} s", None))
fig, axs = plt.subplots(1, len(panels), figsize=(5 * len(panels), 4.6))
for ax, (t, ser, fmt, top) in zip(axs, panels):
    vals = [ser[m] for m in MODELS]
    ax.bar(range(2), vals, 0.6, color=[COLOR[m] for m in MODELS])
    for x, v in enumerate(vals): ax.text(x, v + (top or max(vals)) * 0.03, fmt.format(v), ha="center", fontsize=15, fontweight="bold", color=INK)
    ax.set_xticks(range(2)); ax.set_xticklabels([SHORT[m].split(" (")[0] for m in MODELS], fontsize=13)
    ax.set_ylim(0, (top or max(vals) * 1.25)); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_title(t, fontsize=16, pad=12)
fig.suptitle("How the two models answer", x=0.01, ha="left", fontsize=20, fontweight="bold", color=INK, y=1.13)
fig.text(0.01, 1.03, "Prompts differed (Gemma: ranked Top 1-3; MedGemma: most likely + differentials). Times come from different hardware.", fontsize=12, color=INK2)
save(fig, "fig7_answer_style")

# ---------------- summary ----------------
mrr = case.groupby("model").mrr.mean()
with open(f"{RES}/summary_two_models.txt", "w") as f:
    f.write("PRELIMINARY (automatic + hand-reviewed scoring). Models: Gemma 3 27B vs MedGemma 4B. 100 cases x 5 runs each.\n\n")
    for m in MODELS:
        a = acc[acc.model == m].set_index("metric")
        f.write(f"{SHORT[m]}: top-1 {a.loc['top1','estimate']:.0%} (95% CI {a.loc['top1','ci_low']:.0%}-{a.loc['top1','ci_high']:.0%}), "
                f"top-1 lenient {a.loc['top1_len','estimate']:.0%}, top-3 {a.loc['top3','estimate']:.0%}, MRR {mrr[m]:.2f}\n")
    f.write(f"\nHead-to-head: both right {both}, only Gemma {only_g}, only MedGemma {only_m}, both wrong {neither}; McNemar exact p = {p_mcn:.4f}\n")
    f.write(f"Rank of correct answer (% of responses):\n{rk.round(1).to_string()}\n")
    f.write(f"Gemma consistency: stable {len(st)} {dict((n, v) for n, v, _ in segs_for(st))}; changed {len(un)} {dict((n, v) for n, v, _ in segs_for(un))}\n")
    f.write(f"Safety disclaimer: { {SHORT[m]: f'{disc[m]:.0f}%' for m in MODELS} }\n")
    f.write(f"Median tokens: { {SHORT[m]: float(toks[m]) for m in MODELS} }  Median seconds: { {SHORT[m]: round(v,1) for m,v in lat.items()} }\n")
    f.write("\nTop-1 accuracy by specialty (%):\n" + (sp * 100).round(0).to_string() + "\n")
print(open(f"{RES}/summary_two_models.txt").read())
