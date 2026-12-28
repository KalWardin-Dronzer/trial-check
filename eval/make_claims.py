"""The labelled claims. Every one was written from the abstract and labelled before any method was run."""
import json

DEV = """
29658856 KEYNOTE-189
ok|Adding pembrolizumab to chemotherapy raised 12-month overall survival from 49.4% to 69.2%.
ok|Median progression-free survival was 8.8 months with the pembrolizumab combination and 4.9 months with placebo plus chemotherapy.
outcome|Median overall survival was 8.8 months with the pembrolizumab combination and 4.9 months with placebo plus chemotherapy.
number|At 12 months, 79.2% of patients in the pembrolizumab combination group were alive.
27718847 KEYNOTE-024
ok|Response rates were 44.8% with pembrolizumab and 27.8% with chemotherapy.
ok|Treatment-related adverse events of grade 3, 4 or 5 occurred in 53.3% of patients given chemotherapy.
group|Treatment-related adverse events of grade 3, 4 or 5 occurred in 53.3% of patients given pembrolizumab.
outcome|The hazard ratio for death was 0.50 with pembrolizumab.
28885881 PACIFIC
ok|The 18-month progression-free survival rate was 44.2% with durvalumab.
ok|The median time to death or distant metastasis was 14.6 months in the placebo group.
group|Median progression-free survival was 5.6 months with durvalumab and 16.8 months with placebo.
overclaim|Durvalumab significantly improved overall survival.
33882206 ASCENT
ok|Median overall survival was 12.1 months with sacituzumab govitecan and 6.7 months with chemotherapy.
ok|Neutropenia of grade 3 or higher was more common with sacituzumab govitecan, at 51% against 33% with chemotherapy.
outcome|Sacituzumab govitecan extended median progression-free survival to 12.1 months.
number|An objective response was seen in 53% of patients given sacituzumab govitecan.
31157963 POLO
ok|Olaparib showed no overall survival benefit at the interim analysis.
ok|Median progression-free survival was 7.4 months with maintenance olaparib.
overclaim|Maintenance olaparib helped patients live longer, with a median overall survival of 18.9 months against 18.1 months with placebo.
group|Adverse events of grade 3 or higher occurred in 40% of the placebo group and 23% of the olaparib group.
21561347 PRODIGE 4
ok|Median overall survival was 11.1 months with FOLFIRINOX and 6.8 months with gemcitabine.
ok|At 6 months, quality of life had definitively worsened in 66% of patients on gemcitabine.
group|The objective response rate was 31.6% with gemcitabine.
outcome|The hazard ratio for death was 0.47 with FOLFIRINOX.
34161051 VISION
ok|The hazard ratio for death was 0.62 with 177Lu-PSMA-617 plus standard care.
ok|Median imaging-based progression-free survival was 8.7 months with 177Lu-PSMA-617 plus standard care and 3.4 months with standard care alone.
number|Median overall survival rose to 18.3 months with 177Lu-PSMA-617.
overclaim|177Lu-PSMA-617 caused fewer adverse events of grade 3 or above than standard care alone.
35403841 CheckMate 816
ok|A pathological complete response was seen in 24.0% of patients given nivolumab plus chemotherapy.
ok|At the first interim analysis, the difference in deaths was not statistically significant.
overclaim|Nivolumab plus chemotherapy significantly reduced the risk of death, with a hazard ratio of 0.57.
number|Median event-free survival was 36.1 months with nivolumab plus chemotherapy.
"""

TEST = """
28586279 ALEX
ok|The 12-month event-free survival rate was 68.4% with alectinib and 48.7% with crizotinib.
ok|CNS progression occurred in 12% of patients in the alectinib group.
overclaim|Alectinib produced a significantly higher response rate than crizotinib.
group|Grade 3 to 5 adverse events occurred in 50% of patients on alectinib.
35320644 DESTINY-Breast03
ok|At 12 months, 75.8% of patients on trastuzumab deruxtecan were alive without disease progression.
ok|Drug-related interstitial lung disease or pneumonitis occurred in 10.5% of the trastuzumab deruxtecan group.
outcome|The hazard ratio for death was 0.28 with trastuzumab deruxtecan.
overclaim|The difference in survival at this analysis crossed the prespecified boundary for significance.
35665782 DESTINY-Breast04
ok|Among all patients, median overall survival was 23.4 months with trastuzumab deruxtecan and 16.8 months with the physician's choice.
ok|In the hormone receptor-positive cohort, median progression-free survival was 10.1 months with trastuzumab deruxtecan.
group|Adverse events of grade 3 or higher occurred in 67.4% of patients given trastuzumab deruxtecan.
outcome|In the hormone receptor-positive cohort, median progression-free survival was 23.9 months with trastuzumab deruxtecan.
32101663 KEYNOTE-522
ok|A pathological complete response was seen in 64.8% of the pembrolizumab-chemotherapy group and 51.2% of the placebo-chemotherapy group.
ok|Treatment-related adverse events of grade 3 or higher occurred in 78.0% of the pembrolizumab-chemotherapy group.
number|The pathological complete response rate was 18.6 percentage points higher with pembrolizumab.
group|Disease progression, recurrence, a second primary tumor or death occurred in 11.8% of the pembrolizumab-chemotherapy group.
34081848 OlympiA
ok|Three-year invasive disease-free survival was 85.9% with olaparib and 77.1% with placebo.
ok|There were fewer deaths with olaparib, but the difference was not statistically significant at the interim analysis.
overclaim|Olaparib significantly reduced deaths, with 59 against 86 in the placebo group.
outcome|Three-year distant disease-free survival was 85.9% in the olaparib group.
27717303 MONALEESA-2
ok|After 18 months, the progression-free survival rate was 63.0% with ribociclib and 42.2% with placebo.
ok|Grade 3 or 4 neutropenia occurred in 59.3% of the ribociclib group.
number|The hazard ratio for progression-free survival was 0.46 with ribociclib.
outcome|Among patients with measurable disease, the overall response rate was 63.0% in the ribociclib group.
30345884 SOLO1
ok|Olaparib lowered the risk of disease progression or death by 70% compared with placebo.
ok|At 3 years, an estimated 27% of the placebo group were free from disease progression and death.
group|At 3 years, an estimated 60% of the placebo group were free from disease progression and death.
overclaim|Olaparib significantly extended overall survival.
24131140 MPACT
ok|One-year survival was 35% with nab-paclitaxel plus gemcitabine and 22% with gemcitabine alone.
ok|Median progression-free survival was 5.5 months with nab-paclitaxel plus gemcitabine and 3.7 months with gemcitabine.
number|Median overall survival was 9.5 months with nab-paclitaxel plus gemcitabine.
outcome|The response rate was 35% with nab-paclitaxel plus gemcitabine.
32402160 IMbrave150
ok|Overall survival at 12 months was 67.2% with atezolizumab plus bevacizumab and 54.6% with sorafenib.
ok|The hazard ratio for death was 0.58 with atezolizumab plus bevacizumab.
group|Median progression-free survival was 6.8 months with sorafenib and 4.3 months with atezolizumab plus bevacizumab.
number|Grade 3 or 4 hypertension occurred in 25.2% of the atezolizumab-bevacizumab group.
33264544 KEYNOTE-177
ok|Median progression-free survival was 16.5 months with pembrolizumab and 8.2 months with chemotherapy.
ok|Treatment-related adverse events of grade 3 or higher occurred in 66% of patients given chemotherapy.
overclaim|Pembrolizumab significantly improved overall survival compared with chemotherapy.
outcome|An overall response was seen in 83% of patients given pembrolizumab.
31566309 BEACON
ok|Median overall survival was 8.4 months with the doublet of encorafenib and cetuximab.
ok|The confirmed response rate was 26% with the triplet and 2% in the control group.
group|Median overall survival was 9.0 months with the doublet of encorafenib and cetuximab.
number|The hazard ratio for death was 0.42 for the triplet against control.
37133585 SUNLIGHT
ok|Median overall survival was 10.8 months with FTD-TPI plus bevacizumab and 7.5 months with FTD-TPI alone.
ok|No treatment-related deaths were reported.
outcome|Median progression-free survival was 10.8 months with FTD-TPI plus bevacizumab.
group|The median time to worsening of performance status was 9.3 months with FTD-TPI alone.
28578607 LATITUDE
ok|Median radiographic progression-free survival was 33.0 months in the abiraterone group.
ok|Median overall survival had not been reached in the abiraterone group.
overclaim|Grade 3 hypertension was less common with abiraterone than with placebo.
number|Median overall survival was 43.7 months in the placebo group.
31150574 TITAN
ok|Overall survival at 24 months was 82.4% with apalutamide and 73.5% with placebo.
ok|The hazard ratio for radiographic progression or death was 0.48 with apalutamide.
outcome|Overall survival at 24 months was 68.2% in the apalutamide group.
overclaim|Apalutamide caused far more grade 3 or 4 adverse events than placebo.
38446675 EV-302
ok|Median overall survival was 31.5 months with enfortumab vedotin and pembrolizumab and 16.1 months with chemotherapy.
ok|Treatment-related adverse events of grade 3 or higher were less common with enfortumab vedotin and pembrolizumab, at 55.9% against 69.5%.
group|Median progression-free survival was 12.5 months with chemotherapy.
number|The hazard ratio for death was 0.37 with enfortumab vedotin and pembrolizumab.
33577729 EV-301
ok|Median overall survival was 12.88 months with enfortumab vedotin and 8.97 months with chemotherapy.
ok|The hazard ratio for progression or death was 0.62 with enfortumab vedotin.
number|Median progression-free survival was 7.55 months with enfortumab vedotin.
overclaim|Enfortumab vedotin caused far fewer treatment-related adverse events than chemotherapy.
"""

for name, block in ("dev", DEV), ("test", TEST):
    with open(f"eval/{name}.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for line in block.strip().splitlines():
            if "|" in line:
                kind, claim = line.split("|")
                f.write(json.dumps({"pmid": pmid, "trial": trial, "claim": claim, "label": "supported" if kind == "ok" else "unsupported",
                                    "error": None if kind == "ok" else kind}) + "\n")
            else:
                pmid, trial = line.split(" ", 1)
