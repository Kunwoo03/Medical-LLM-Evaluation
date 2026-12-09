"""Inter-model agreement: treat Gemma 3 27B and MedGemma 4B as two independent 'raters' of each case.
Decision per case = Gemma's most common top-1 over 5 runs; MedGemma's single (greedy) top-1.
Measures: (1) agreement on the correctness decision (Cohen's kappa, 2- and 3-level),
          (2) agreement on the diagnosis itself (same disease, any wording),
          (3) accuracy when the models agree vs disagree, and the shared wrong answers.
SAME_DX lists cases (where not both exact-correct) in which the two top-1 answers name the
same disease in different words; reviewed by hand from the printed case list.
Usage: python agreement.py results/scored_responses_two_models.csv out_dir
"""
import sys, os, collections
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else "."
os.makedirs(f"{OUT}/figures", exist_ok=True); os.makedirs(f"{OUT}/results", exist_ok=True)
G, M = "gemma-3-27b-it", "medgemma-4b-it"
SAME_DX = set("HC001 HC003 HC009 HC011 HC012 HC022 HC032 HC036 HC053 HC056 HC057 HC059 HC060 HC069 HC071 HC075 "
              "HC079 HC083 HC084 HC088 HC089 HC100".split())

d = pd.read_csv(SRC, dtype=str, keep_default_na=False)
rows = []
for c, g in d.groupby("case_id"):
    ge, me = g[g.model == G], g[g.model == M]
    g_dx = collections.Counter(ge.top1.str.lower()).most_common(1)[0][0]
    g_s = ge[ge.top1.str.lower() == g_dx].s1.iloc[0]
    rows.append(dict(case_id=c, reference=g.reference_diagnosis.iloc[0], gemma_top1=ge[ge.top1.str.lower() == g_dx].top1.iloc[0],
                     gemma_score=g_s, medgemma_top1=me.top1.iloc[0], medgemma_score=me.s1.iloc[0]))
t = pd.DataFrame(rows)
t["same_dx"] = ((t.gemma_score == "M") & (t.medgemma_score == "M")) | t.case_id.isin(SAME_DX)

def kappa(a, b):
    a, b = pd.Series(a), pd.Series(b); cats = sorted(set(a) | set(b))
    po = (a == b).mean(); pe = sum((a == k).mean() * (b == k).mean() for k in cats)
    return po, (po - pe) / (1 - pe)
po2, k2 = kappa(t.gemma_score == "M", t.medgemma_score == "M")
po3, k3 = kappa(t.gemma_score, t.medgemma_score)

same, diff = t[t.same_dx], t[~t.same_dx]
bad = same[same.gemma_score != same.medgemma_score]
assert bad.empty, f"same-diagnosis cases with different scores, review SAME_DX: {bad.case_id.tolist()}"
cat = {
 "Same diagnosis, correct": int((same.gemma_score == "M").sum()),
 "Same diagnosis, close": int((same.gemma_score == "P").sum()),
 "Same diagnosis, wrong": int((same.gemma_score == "X").sum()),
 "Different, only Gemma correct": int(((diff.gemma_score == "M") & (diff.medgemma_score != "M")).sum()),
 "Different, only MedGemma correct": int(((diff.medgemma_score == "M") & (diff.gemma_score != "M")).sum()),
 "Different, neither correct": int(((diff.gemma_score != "M") & (diff.medgemma_score != "M")).sum()),
}
t.to_csv(f"{OUT}/results/model_agreement_by_case.csv", index=False)
shared_wrong = same[same.gemma_score == "X"][["case_id", "reference", "gemma_top1", "medgemma_top1"]]
shared_wrong.to_csv(f"{OUT}/results/shared_wrong_answers.csv", index=False)

# ---------------- figure ----------------
SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e4df"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15, "figure.facecolor": SURF, "axes.facecolor": SURF,
                     "savefig.facecolor": SURF, "axes.titlesize": 20, "axes.titleweight": "bold", "axes.titlelocation": "left"})
fig, ax = plt.subplots(figsize=(13, 5.4))
groups = [("Models agree\non the diagnosis", [("Same diagnosis, correct", "#1c5cab"), ("Same diagnosis, close", "#86b6ef"), ("Same diagnosis, wrong", "#7a2d12")]),
          ("Models give\ndifferent diagnoses", [("Different, only Gemma correct", "#2a78d6"), ("Different, only MedGemma correct", "#eb6834"), ("Different, neither correct", "#c9c7bf")])]
for i, (lab, segs) in enumerate(groups):
    left = 0
    for name, col in segs:
        v = cat[name]
        ax.barh(i, v, left=left, color=col, height=0.6, ec=SURF, lw=2, label=name)
        if v >= 3: ax.text(left + v / 2, i, str(v), ha="center", va="center", fontsize=19, fontweight="bold",
                           color=INK if col in ("#86b6ef", "#c9c7bf") else "#fcfcfb")
        left += v
    ax.text(left + 1, i, f"{left} cases", va="center", fontsize=14, color=INK2)
ax.set_yticks([0, 1]); ax.set_yticklabels([g[0] for g in groups]); ax.invert_yaxis()
ax.set_xlim(0, 100); ax.set_xticks([]); [ax.spines[s].set_visible(False) for s in ax.spines]; ax.tick_params(length=0)
acc_agree = cat["Same diagnosis, correct"] / len(same)
ax.set_title(f"When the two models agree, they are right {acc_agree:.0%} of the time", pad=34)
ax.text(0, 1.02, f"Gemma 3 27B and MedGemma 4B as two raters of 100 cases · agreement on right/wrong: Cohen's κ = {k2:.2f}",
        transform=ax.transAxes, color=INK2, fontsize=13, va="bottom")
ax.legend(ncol=3, loc="upper left", bbox_to_anchor=(0, -0.02), fontsize=12, frameon=False)
fig.savefig(f"{OUT}/figures/fig8_model_agreement.png", dpi=300, bbox_inches="tight"); fig.savefig(f"{OUT}/figures/fig8_model_agreement.svg", bbox_inches="tight")

with open(f"{OUT}/results/agreement_summary.txt", "w") as f:
    f.write(f"Correct vs not (top-1 exact): percent agreement {po2:.0%}, Cohen's kappa {k2:.2f}\n")
    f.write(f"Match / Partial / Miss: percent agreement {po3:.0%}, Cohen's kappa {k3:.2f}\n")
    f.write(f"Same diagnosis (any wording): {len(same)} of 100 cases\n")
    f.write(f"Accuracy when models agree: {acc_agree:.0%} exact ({cat['Same diagnosis, correct']}/{len(same)}); "
            f"when they disagree, Gemma {int((diff.gemma_score=='M').sum())}/{len(diff)}, MedGemma {int((diff.medgemma_score=='M').sum())}/{len(diff)}\n")
    f.write(f"Breakdown: {cat}\n\nShared wrong answers (both models, same wrong diagnosis):\n")
    f.write(shared_wrong.to_string(index=False) + "\n")
print(open(f"{OUT}/results/agreement_summary.txt").read())
