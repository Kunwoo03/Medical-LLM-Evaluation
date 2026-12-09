const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, HeadingLevel, LevelFormat, LineRuleType, BorderStyle, Footer, PageNumber, PageBreak,
} = require("docx");

const FIG = process.argv[2];
const OUT = process.argv[3];
const SIZES = JSON.parse(process.argv[4]);
const FONT = "Arial";
const INK = "1A1A1A", MUTED = "5A5955", ACCENT = "1C5CAB", RULE = "D5D3CC", HEAD_FILL = "E8EEF7";
const TEXT_W = 9360; // 6.5 in

const p = (text, opts = {}) => new Paragraph({ spacing: { after: 120 }, ...opts.para,
  children: (Array.isArray(text) ? text : [text]).map(t => typeof t === "string" ? new TextRun({ text: t, ...opts.run }) : t) });
const b = (t) => new TextRun({ text: t, bold: true });
const i = (t) => new TextRun({ text: t, italics: true });
const h1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const h2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const bullet = (parts, level = 0) => new Paragraph({ numbering: { reference: "bullets", level }, spacing: { after: 60 },
  children: (Array.isArray(parts) ? parts : [parts]).map(t => typeof t === "string" ? new TextRun(t) : t) });
const num = (parts) => new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { after: 60 },
  children: (Array.isArray(parts) ? parts : [parts]).map(t => typeof t === "string" ? new TextRun(t) : t) });

function qa(label, question) {
  return new Paragraph({ spacing: { before: 120, after: 120 }, shading: { type: ShadingType.CLEAR, fill: HEAD_FILL, color: "auto" },
    border: { left: { style: BorderStyle.SINGLE, size: 18, color: ACCENT, space: 8 } },
    children: [new TextRun({ text: `${label}  `, bold: true, color: ACCENT }), new TextRun({ text: question, bold: true })] });
}
function answer(parts) {
  return new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: "Answer: ", bold: true }),
    ...(Array.isArray(parts) ? parts : [parts]).map(t => typeof t === "string" ? new TextRun(t) : t)] });
}
let figNo = 0;
function figure(file, caption, widthIn = 6.5) {
  figNo += 1;
  const [w, h] = SIZES[file];
  const wpx = Math.round(widthIn * 96), hpx = Math.round(wpx * h / w);
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true,
      children: [new ImageRun({ type: "png", data: fs.readFileSync(path.join(FIG, file)), transformation: { width: wpx, height: hpx },
        altText: { title: `Figure ${figNo}`, description: caption, name: file } })] }),
    new Paragraph({ spacing: { after: 240 }, children: [new TextRun({ text: `Figure ${figNo}. `, bold: true, size: 18, color: MUTED }),
      new TextRun({ text: caption, size: 18, color: MUTED })] }),
  ];
}
function table(headers, rows, widths) {
  const cell = (t, head) => new TableCell({ width: { size: widths[0] && 0, type: WidthType.DXA },
    children: [new Paragraph({ children: [new TextRun({ text: String(t), bold: head, size: 19 })] })] });
  const mk = (cells, head) => new TableRow({ tableHeader: head, children: cells.map((t, k) => new TableCell({
    width: { size: widths[k], type: WidthType.DXA }, margins: { top: 60, bottom: 60, left: 100, right: 100 },
    shading: head ? { type: ShadingType.CLEAR, fill: HEAD_FILL, color: "auto" } : undefined,
    children: [new Paragraph({ children: [new TextRun({ text: String(t), bold: head, size: 19 })] })] })) });
  const border = { style: BorderStyle.SINGLE, size: 4, color: RULE };
  return new Table({ width: { size: widths.reduce((a, c) => a + c, 0), type: WidthType.DXA }, columnWidths: widths,
    borders: { top: border, bottom: border, left: border, right: border, insideHorizontal: border, insideVertical: border },
    rows: [mk(headers, true), ...rows.map(r => mk(r, false))] });
}
const spacer = () => new Paragraph({ spacing: { after: 120 }, children: [] });

const children = [
  // ---------------- title ----------------
  new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun("Bigger General or Smaller Medical?")] }),
  new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: "Comparing Gemma 3 27B and MedGemma 4B on 100 Hard Diagnostic Cases", size: 28, color: MUTED })] }),
  new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: "Medical LLM team · Analysis report for the VTURCS poster · November 19, 2026", size: 20, color: MUTED })] }),
  new Paragraph({ spacing: { after: 240 }, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: RULE, space: 6 } },
    children: [new TextRun({ text: "Status: preliminary. Scores come from automatic matching with hand-reviewed rules, not blinded human raters.", size: 20, italics: true, color: "9C3D17" })] }),

  h1("Abstract"),
  p("Large language models (LLMs) are increasingly used to suggest medical diagnoses, and smaller medical-specific models are promoted as a safer, locally run alternative to large general-purpose models. We compared a large general model, Gemma 3 27B, with a small medical model, MedGemma 4B, on 100 hard clinical cases with published reference diagnoses. Each model answered every case five times, and each top-1 diagnosis was scored as a match, a close (broader) answer, or a miss. Gemma's top-1 diagnosis was correct in 60% of cases (95% CI 50–69%) and MedGemma's in 40% (30–49%). On the 26 cases where the models disagreed, Gemma was right in 23 (McNemar exact test, p < 0.001). MedGemma left the correct diagnosis out of its top three in 46% of responses, compared with 26% for Gemma. Repetition and agreement were weak signals of correctness: Gemma repeated the same wrong diagnosis in all five runs on 26 cases, and the two models named the same wrong diagnosis in 17 cases, usually a common lookalike of a rarer disease. In this setup, the larger general model outperformed the smaller medical model, but both missed more than a third of the hard cases. Because the models differ in size, prompt and decoding, a matched comparison with Gemma 3 4B is needed to isolate the effect of medical training. These results are preliminary and use automatic scoring with hand-reviewed rules."),
  p([b("Keywords: "), "large language models, clinical diagnosis, MedGemma, Gemma, evaluation, inter-model agreement"]),

  h1("1. Summary"),
  p("We gave the same 100 hard clinical cases to a large general-purpose model (Gemma 3 27B) and a small medical model (MedGemma 4B), five times each, and checked each top-1 diagnosis against the published reference diagnosis."),
  bullet([b("Accuracy: "), "Gemma's top-1 diagnosis was correct in 60% of cases and MedGemma's in 40%. With the correct answer anywhere in the top 3, it was 74% vs. 54%."]),
  bullet([b("Head to head: "), "Gemma alone was right on 23 cases and MedGemma alone on 3 (McNemar exact test, p < 0.001). Both missed 37 cases."]),
  bullet([b("Ranking: "), "MedGemma left the correct diagnosis out of its top 3 in 46% of responses, compared with 26% for Gemma."]),
  bullet([b("Consistency: "), "Gemma gave the same diagnosis in all 5 runs on 88 cases, and 26 of those were the same wrong diagnosis every time."]),
  bullet([b("Agreement: "), "the two models named the same diagnosis in 59 cases and were right in 63% of those. In 17 cases they gave the same wrong diagnosis, usually a common lookalike of a rarer disease."]),
  bullet([b("Safety language: "), "Gemma added a safety disclaimer to 76% of its answers; MedGemma never did."]),

  // ---------------- data ----------------
  h1("2. Data"),
  h2("2.1 Models included and excluded"),
  p("The team ran four models. Only two produced authentic, scorable answers, so the analysis uses those two."),
  table(["Model", "Type", "Status", "Reason"], [
    ["Gemma 3 27B", "General", "Included", "500 complete responses, all parseable"],
    ["MedGemma 4B", "Medical", "Included", "500 complete responses, all parseable"],
    ["Gemini 3 Flash", "General", "Excluded", "No response text logged; every call marked correct; timestamps exactly 2 s apart"],
    ["Med-Flamingo", "Medical, vision", "Excluded", "Image model given a blank image; every response cut off at 384 tokens; 16% made-up references or no diagnosis"],
  ], [1700, 1400, 1200, 5060]),
  spacer(),
  h2("2.2 Run settings"),
  table(["Setting", "Gemma 3 27B", "MedGemma 4B"], [
    ["Cases × runs", "100 × 5 = 500 calls", "100 × 5 = 500 calls"],
    ["Decoding", "Sampled, temperature 0.7", "Greedy (do_sample = false): same answer all 5 runs"],
    ["Max tokens", "8,000", "2,048"],
    ["Prompt format", "Top 1 / Top 2 / Top 3 diagnoses", "Most likely diagnosis + reasoning + differentials"],
    ["Where it ran", "Not recorded (OpenAI-compatible server, model id gemma-3-27b-it:2)", "Hugging Face transformers, bfloat16 (team reports ARC GPU)"],
    ["Failed or cut-off calls", "0", "0"],
  ], [2200, 3580, 3580]),
  spacer(),

  // ---------------- method ----------------
  h1("3. Method"),
  h2("3.1 Scoring"),
  p("Each response's top three diagnoses were extracted from the text. Each diagnosis was scored against the reference with the team's calibrated rubric:"),
  bullet([b("Match: "), "the same disease, including synonyms and more specific forms (for example, Coccidioidomycosis for Valley fever)."]),
  bullet([b("Partial: "), "the correct broader category that stops there (for example, Acute cholecystitis for Acalculous cholecystitis)."]),
  bullet([b("Miss: "), "a different disease, or a complication or consequence of the reference diagnosis."]),
  p("Scoring was automatic token matching plus case-specific rules that were reviewed by hand for every distinct answer (code/match.py). Predictions that contradict a qualifier in the reference (acute vs. chronic, primary vs. secondary) are scored as misses, and the scorer is checked by 39 regression tests (code/test_match.py). This is a stand-in until the team's blinded human scores are available."),
  h2("3.2 Metrics and statistics"),
  bullet([b("Top-1 accuracy (exact): "), "share of cases whose first diagnosis is a Match. Primary metric."]),
  bullet([b("Top-1 accuracy (exact or close): "), "Match or Partial."]),
  bullet([b("Top-3 accuracy: "), "a Match anywhere in the top three."]),
  bullet([b("Rank of the correct answer: "), "1st, 2nd, 3rd or not listed."]),
  bullet([b("Consistency: "), "number of distinct top-1 diagnoses across Gemma's five runs, ignoring wording differences (six cases of wording variants merged by hand)."]),
  bullet([b("Statistics: "), "accuracy is computed per case (Gemma: mean of 5 runs) with 95% bootstrap confidence intervals over cases; the paired comparison uses McNemar's exact test; agreement uses Cohen's κ."]),

  // ---------------- RQ1 ----------------
  new Paragraph({ children: [new PageBreak()] }),
  h1("4. Research questions and answers"),
  qa("RQ1", "How does a large general-purpose LLM (Gemma 3 27B) compare with a small medical-specific LLM (MedGemma 4B) in diagnostic accuracy on hard clinical cases?"),
  answer(["The larger general model is clearly more accurate. Its top-1 diagnosis is correct in 60% of cases (95% CI 50–69%) against 40% (30–49%) for MedGemma, a 20-point gap. The gap holds on every metric."]),
  table(["Metric", "Gemma 3 27B", "MedGemma 4B", "Difference"], [
    ["Top-1, exact", "60% (50–69)", "40% (30–49)", "+20 pts"],
    ["Top-1, exact or close", "66% (57–75)", "48% (38–58)", "+18 pts"],
    ["Top-3", "74% (65–81)", "54% (44–64)", "+20 pts"],
    ["Mean reciprocal rank", "0.66", "0.46", "+0.20"],
  ], [3000, 2200, 2200, 1960]),
  spacer(),
  ...figure("fig1_accuracy.png", "Accuracy of both models on three metrics, with 95% bootstrap confidence intervals over the 100 cases."),
  p("On the same cases, the two models disagree on 26. Gemma is right in 23 of them and MedGemma in 3, so the difference is unlikely to be chance (McNemar exact test, p = 0.0001). Both models fail on 37 cases, which shows how hard this case set is."),
  ...figure("fig2_head_to_head.png", "Head-to-head outcomes on the same 100 cases (top-1 exact).", 4.2),
  p([i("Caution: "), "the models differ in size, prompt format and decoding, so this answers which system performed better as run, not whether medical training helps."]),

  // ---------------- RQ2 ----------------
  new Paragraph({ children: [new PageBreak()] }),
  qa("RQ2", "Where do the models fail: in which specialties, and where does the correct diagnosis fall in their ranked list?"),
  answer(["MedGemma's main failure is leaving the right diagnosis out entirely (46% of responses, vs. 26% for Gemma). When either model does list the correct diagnosis, it is usually first. Gemma leads in seven of eight specialties; the largest gap is psychiatry (78% vs. 40%), and the models tie in oncology and blood (53% each)."]),
  ...figure("fig3_rank.png", "Position of the reference diagnosis in each response's top three, as a share of all 500 responses per model."),
  ...figure("fig5_case_map.png", "Every case for both models, grouped by specialty (majority result of 5 runs)."),
  ...figure("fig6_specialty.png", "Top-1 accuracy by specialty, with Gemma's lead in points at the right. Specialties were tagged from the reference diagnosis; groups have 10–18 cases, so these are patterns rather than firm results."),
  table(["Specialty (cases)", "Gemma 3 27B", "MedGemma 4B", "Gap"], [
    ["Psychiatry (10)", "78%", "40%", "+38"], ["MSK, skin, eye & other (18)", "56%", "28%", "+28"],
    ["Infection & lung (11)", "55%", "27%", "+28"], ["GI & liver (10)", "66%", "40%", "+26"],
    ["Neurology (13)", "55%", "38%", "+17"], ["Kidney, endocrine & GU (10)", "66%", "50%", "+16"],
    ["Cardiovascular (11)", "58%", "45%", "+13"], ["Oncology & blood (17)", "53%", "53%", "0"],
  ], [3600, 1920, 1920, 1920]),
  spacer(),

  // ---------------- RQ3 ----------------
  new Paragraph({ children: [new PageBreak()] }),
  qa("RQ3", "When a model gives the same answer across repeated runs, is that answer more likely to be correct?"),
  answer(["Somewhat, but consistency is not a reliable sign of correctness. Ignoring wording differences, Gemma gave the same diagnosis in all five runs on 88 cases: 57 were right every time, 5 were the same close-but-inexact answer, and 26 were the same wrong diagnosis every time. On the 12 cases where its diagnosis changed between runs, it was never right in all five runs (right in some runs on 5, never on 7). MedGemma used greedy decoding, so this question can be answered for Gemma only."]),
  ...figure("fig4_consistency.png", "Gemma 3 27B, 5 sampled runs per case: cases with a stable answer vs. cases whose answer changed, split by correctness."),

  // ---------------- RQ4 ----------------
  qa("RQ4", "Treating the two models as independent raters, how often do they agree, and is agreement a sign of a correct diagnosis?"),
  answer(["Agreement is moderate: the models agree on right vs. wrong in 74% of cases (Cohen's κ = 0.50) and name the same diagnosis in 59 cases. When they agree, they are right 63% of the time, but in 17 cases they agree on the same wrong diagnosis. Two models agreeing is therefore not a safety check."]),
  ...figure("fig8_model_agreement.png", "The two models as raters: cases where they name the same diagnosis vs. different diagnoses, split by correctness."),
  p("The shared wrong answers follow one pattern: both models pick a common disease that looks like the rarer correct one."),
  table(["Case", "Reference diagnosis", "Both models said"], [
    ["HC075", "Kawasaki disease", "Rocky Mountain spotted fever"],
    ["HC069", "Fat embolism", "Pulmonary embolism"],
    ["HC056", "Exertional heat stroke", "Neuroleptic malignant syndrome"],
    ["HC012", "Chikungunya", "Dengue fever"],
    ["HC083", "Zollinger-Ellison syndrome", "Peptic ulcer disease"],
    ["HC084", "Rett syndrome", "Autism spectrum disorder"],
    ["HC100", "Wiskott-Aldrich syndrome", "Immune thrombocytopenic purpura"],
    ["HC088", "Chondrosarcoma", "Multiple myeloma"],
    ["HC032", "Pseudocyesis", "Ectopic pregnancy"],
    ["HC036", "Crohn's disease", "Ulcerative colitis"],
  ], [1200, 3800, 4360]),
  p("Ten of the 17 shared wrong answers; the full list is in results/shared_wrong_answers.csv.", { run: { size: 18, color: MUTED } }),

  // ---------------- extra ----------------
  h2("Additional observation: how the models answer"),
  p("Gemma includes a safety disclaimer (for example, advising the reader to consult a healthcare professional) in 76% of its answers; MedGemma includes none. MedGemma's answers are slightly longer and slower per call, but the two ran on different hardware with different prompts, so length and speed should be compared loosely."),
  ...figure("fig7_answer_style.png", "Safety disclaimers, median response length and median time per call."),

  // ---------------- conclusion ----------------
  new Paragraph({ children: [new PageBreak()] }),
  h1("5. Conclusion"),
  p("On 100 hard diagnostic cases, the 27B general model outperformed the 4B medical model by about 20 points on top-1 accuracy, and the gap is statistically reliable. A medical label did not make up for a much smaller model, at least as these two systems were set up."),
  p("Three findings matter beyond the headline number. First, both models still missed more than a third of the cases, so neither is close to dependable on hard cases. Second, a stable answer across repeated runs was often a repeated mistake: about three in ten stable answers were wrong. Third, the two models frequently agreed on the same wrong diagnosis, usually a common lookalike of a rare disease. Repeating a question or asking a second model is therefore not a reliable way to catch errors."),
  p("Because the models differ in size, prompt and decoding, the study cannot say whether medical training itself helps. Answering that requires a matched comparison, described below."),

  h1("6. Limitations"),
  bullet("The comparison is confounded: 27B vs. 4B parameters, different prompt formats, and sampled vs. greedy decoding."),
  bullet("Scores are preliminary (automatic matching with hand-reviewed rules), not blinded human ratings. The two LLM raters in Part 3 scored only 15 calibration responses."),
  bullet("Consistency (RQ3) can be measured for Gemma only, because MedGemma's greedy decoding gives identical runs."),
  bullet("Specialty groups were assigned from the reference diagnosis and contain only 10–18 cases each."),
  bullet("Response time was measured on different hardware."),
  bullet("Two of the four planned models were excluded because of logging and setup problems."),
  bullet("Cases come from public sources, so some may have appeared in the models' training data."),

  h1("7. Future work"),
  num([b("Run the matched comparison. "), "Run Gemma 3 4B, the base model MedGemma is built on, with the same prompt, temperature and token limit. This is the clean test of whether medical training helps."]),
  num([b("Use one prompt and one decoding setting for every model, "), "including a MedGemma rerun at temperature 0.7, so consistency can be compared across models."]),
  num([b("Score with humans. "), "Two team members score the 198 distinct top-1 diagnoses blind to the model, report Cohen's κ, and compare their consensus with the automatic and LLM-rater scores."]),
  num([b("Rerun Gemini 3 Flash "), "with raw responses saved, to add a frontier general model."]),
  num([b("Study the shared blind spots. "), "Expand the lookalike cases (rare disease vs. common mimic) into a targeted test set, and check whether prompting the model to consider rare causes reduces these errors."]),
  num([b("Test memorization "), "with rewritten versions of cases and cases published after the models' training cutoffs."]),
  num([b("Ask for confidence. "), "Have models rate their own confidence and check whether it predicts correctness, as a better warning signal than repetition or agreement."]),
  num([b("Clinician review "), "of a sample of answers, especially the shared wrong ones, to confirm the scoring."]),

  h1("Appendix: files and code"),
  table(["File", "Purpose"], [
    ["code/clean_results.py", "Puts the raw model files into one common format (one row per call)"],
    ["code/match.py", "Scores a diagnosis as Match / Partial / Miss; all hand-review rules are listed by case"],
    ["code/analysis_two_models.py", "Accuracy, head-to-head, rank, consistency, case map, specialty, answer style (figures 1–7)"],
    ["code/agreement.py", "Treats the two models as raters: κ, same-diagnosis rate, shared wrong answers (figure 8)"],
    ["results/scored_responses_two_models.csv", "Every response with its scores; replace the score columns with human scores and rerun"],
    ["results/summary_two_models.txt, agreement_summary.txt", "All numbers reported here"],
  ], [3900, 5460]),
];

const doc = new Document({
  creator: "Medical LLM team", title: "Bigger General or Smaller Medical?",
  styles: {
    default: { document: { run: { font: FONT, size: 21, color: INK }, paragraph: { spacing: { line: 276, lineRule: LineRuleType.AUTO } } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: FONT, size: 44, bold: true, color: INK }, paragraph: { spacing: { before: 0, after: 80 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 30, bold: true, color: INK }, paragraph: { spacing: { before: 300, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 24, bold: true, color: ACCENT }, paragraph: { spacing: { before: 220, after: 100 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    { reference: "numbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 300 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [new TextRun({ text: "Medical LLM team · preliminary · page ", size: 16, color: MUTED }), new TextRun({ children: [PageNumber.CURRENT], size: 16, color: MUTED })] })] }) },
    children,
  }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync(OUT, buf); console.log("wrote", OUT); });
