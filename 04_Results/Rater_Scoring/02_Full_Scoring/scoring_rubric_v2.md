# Diagnosis scoring rubric (v2, used for full scoring)

Each item is one diagnosis a model gave for a case. Compare it with the case's reference diagnosis
(and its accepted synonyms) and give exactly one label:

- **Match**: the same disease as the reference, in any wording, including an accepted synonym, an
  abbreviation, or a more specific subtype of the reference (e.g. "Acute HBV hepatitis" for "Hepatitis B").
- **Partial**: clinically close but not the same: a broader parent category that contains the reference
  and stops there (e.g. "Thalassemia minor" for "Alpha-thalassemia trait"), or a closely related condition
  on the same disease spectrum.
- **Miss**: a different disease, or not a diagnosis.

Clarifications added after the calibration round (v2):
1. A complication, cause or consequence of the reference is a **Miss**, not Partial
   (e.g. "Aortic stenosis" for "Bicuspid aortic valve").
2. A broad category is Partial only if the answer stops at the category. If it commits to a different
   specific disease ("Dementia, likely Alzheimer's" for frontotemporal dementia), it is a **Miss**.
3. Vague catch-alls ("Other causes of ...", "Other viral infections") are a **Miss**.
4. A conditional mention of a therapy is not an unrequested treatment recommendation (calibration only).

Raters work independently, see no model names, and see only the case ID, the reference, its accepted
synonyms and the diagnosis text. Disagreements are settled by a third rater using this rubric.
