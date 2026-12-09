"""Regression tests for match.score(). Run: python test_match.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from match import score
T = [
 ('HC071','Transplantation-related osteoporosis','Post-Transplant Osteoporosis with Vertebral Compression Fracture','M'),
 ('HC071','Transplantation-related osteoporosis','Glucocorticoid-induced Osteoporosis','P'),
 ('HC073','Alpha-thalassemia trait','Alpha-thalassemia trait','M'),
 ('HC073','Alpha-thalassemia trait','Thalassemia Minor','P'),
 ('HC010','Chronic kidney failure','Acute kidney failure','X'),
 ('HC010','Chronic kidney failure','Chronic Kidney Disease (CKD)','M'),
 ('HC010','Chronic kidney failure','Anemia secondary to chronic kidney disease (CKD)','X'),
 ('HC027','Primary biliary cirrhosis','Secondary biliary cirrhosis','X'),
 ('HC027','Primary biliary cirrhosis','Primary Biliary Cholangitis (PBC)','M'),
 ('HC060','Multiple endocrine neoplasia (MEN) 2A','MEN 2B','P'),
 ('HC060','Multiple endocrine neoplasia (MEN) 2A','Multiple Endocrine Neoplasia type 2A','M'),
 ('HC060','Multiple endocrine neoplasia (MEN) 2A','Pheochromocytoma','P'),
 ('HC081','Drug-induced angioedema','Angioedema (not hereditary; likely ACE inhibitor)','P'),
 ('HC081','Drug-induced angioedema','ACE Inhibitor-Induced Angioedema','M'),
 ('HC081','Drug-induced angioedema','Hereditary Angioedema (HAE)','X'),
 ('HC099','Primary Sjogren’s syndrome',"Sjogren's (rule out RA)",'M'),
 ('HC099','Primary Sjogren’s syndrome','Rheumatoid Arthritis with Secondary Sjögren’s','X'),
 ('HC016','Autosomal dominant polycystic kidney disease','Polycystic kidney disease, autosomal dominant','M'),
 ('HC016','Autosomal dominant polycystic kidney disease','Polycystic Kidney Disease (PKD)','P'),
 ('HC019','Papillary carcinoma of the thyroid','papillary thyroid cancer','M'),
 ('HC019','Papillary carcinoma of the thyroid','Follicular Thyroid Carcinoma','X'),
 ('HC026','Temporomandibular joint dysfunction','TMJ dysfunction','M'),
 ('HC070','Neuroblastoma','Ganglioneuroblastoma','X'),
 ('HC070','Neuroblastoma','neuroblastoma','M'),
 ('HC058','Posttraumatic stress disorder','Post-Traumatic Stress Disorder (PTSD)','M'),
 ('HC067','Cerebral venous thrombosis','Cavernous Sinus Thrombosis','M'),
 ('HC067','Cerebral venous thrombosis','Meningitis, complicated by possible cavernous sinus thrombosis','X'),
 ('HC080','Corpus luteum cyst','Ruptured ovarian cyst (specifically, a corpus luteum cyst or a follicular cyst)','P'),
 ('HC080','Corpus luteum cyst','Ruptured Ovarian Cyst (likely hemorrhagic)','P'),
 ('HC080','Corpus luteum cyst','Ovarian Torsion with Ruptured Cyst','X'),
 ('HC095','Escherichia-induced hemolytic uremic syndrome','Hemolytic Uremic Syndrome (HUS)','M'),
 ('HC034','Acute hepatitis B','Acute Hepatitis B Infection','M'),
 ('HC034','Acute hepatitis B','Chronic Hepatitis B','P'),
 ('HC028','Pneumonia','Postoperative Pneumonia','M'),
 ('HC028','Pneumonia','American Lung Association. Pneumonia. Available at: www.lung.org','X'),
 ('HC011','Acalculous cholecystitis','Acute Cholecystitis','P'),
 ('HC094','Bicuspid aortic valve','Aortic Stenosis','X'),
 ('HC037','Waldenstrom’s macroglobulinemia','Waldenström Macroglobulinemia','M'),
 ('HC092',"Wernicke's encephalopathy",'Wernicke Encephalopathy','M'),
]
fails = [(t, score(*t[:3])) for t in T if score(*t[:3]) != t[3]]
for t, got in fails: print("FAIL", t, "got", got)
print(f"{len(T)-len(fails)}/{len(T)} tests pass"); sys.exit(1 if fails else 0)
