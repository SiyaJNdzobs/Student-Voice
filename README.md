# Student-Voice

**Transparent grievance-to-resolution, early-warning, and risk-education platform for South African higher education institutions** *(DIRISA Student Datathon Challenge 2026 — Team OptiMinds, Sol Plaatje University)*.

Opted Challenge Pillars: **Early Intervention** and **Education**, with **Sasria** integrated as a core institutional resilience stakeholder while strictly upholding students' right to lawful, peaceful protest.

**Deployed App:** `[Live App Link — Local Ready via streamlit run App/app.py | Cloud URL Pending]`

---

## What the App Does

**Student-Voice** replaces fragmented letters, emails, and unlogged meetings with one transparent workspace across a public National Overview and four connected portals (`App/app.py` + `App/engine.py`):
1. **National Stability & Risk Overview (Landing Page):** Displays the `2000–2026` national higher-education infrastructure damage timeline (`Q1021`, `SAnews`, `Business Day`, `Ministry`, `Parliament/DM`), academic-calendar protest seasonality (`SCAD`), and coded grievance drivers (`57.1%` funding/fees), alongside core Sasria special-risk context and portal entry cards.
2. **Student Portal:** Submit private queries or collective petitions, preview automated Hybrid NLP routing (`conf < 0.65` human review flag), inspect external-agency tags (`NSFAS`, `DHET`, `Municipality`), contest classifications, and track live SLA progress.
3. **SRC & Handler Queue:** Prioritizes tickets by SLA urgency and repeat/collective escalation stage, filters external bottlenecks, and logs confirmed handler corrections into `Monitoring/handler_corrections_log.csv`.
4. **Management Dashboard & Core Sasria Resilience Hub:** Shows the campus-level `Low (<35)`, `Medium (35–64)`, and `High (>=65)` Early-Warning Scorecard (`0.766` ROC-AUC), live stress simulator, and an isolated **Sasria Resilience Hub** (strictly walled off from all student grievance records).
5. **Learn Hub & Platform Transparency:** Explains query routing, SLA timelines, peaceful protest protections, and verified empirical costs of property damage.

### Run Locally
```bash
pip install -r requirements.txt
streamlit run App/app.py
```

---

## Project Structure

```text
Student-Voice/
├── Docs/                                      # Challenge brief, living design log & Final Proposed Solution
│   ├── DIRISA_Student_Challenge_Brief_2026_FINAL 1.pdf
│   ├── Proposed_Solution.md                   # Final data-informed solution text
│   ├── Proposed_Solution.pdf                  # Final 5-page formatted solution document
│   ├── problem_understanding.md               # Verified business & data understanding
│   └── README.md                              # Living progress & architecture log
├── Data/
│   ├── Raw/                                   # Read-only collected & provided datasets (38 files)
│   ├── Clean/                                 # Cleaned tables (40 CSVs) & engineered Features/ (6 CSVs)
│   └── Merged/                                # 34 verified empirical & reference CSVs for EDA
├── Notebooks/                                 # End-to-end documented notebooks (Stages 01–05)
│   ├── 01_data_collection and cleaning/       # Collection and Cleaning1, 2, 3 (.ipynb)
│   ├── 02_Exploratory Data Analysis/          # Student_Voice_Comprehensive_EDA.ipynb (all 34 Merged CSVs)
│   ├── 03_feature_engineering/                # Student_Voice_Feature_Engineering.ipynb
│   ├── 04_modeling/                           # Student_Voice_Modeling.ipynb
│   └── 05_model_evaluation/                   # Student_Voice_Model_Evaluation.ipynb
├── Models/                                    # Saved pipelines, scorecard config & evaluation_summary.json
├── App/                                       # Deployed dashboard application (Stage 6)
├── Monitoring/                                # Drift & retraining monitoring logs
└── requirements.txt
```

---

## End-to-End Data & Modeling Pipeline

1. **Collection & Cleaning (`01_data_collection and cleaning/`):** Scraped/parsed parliamentary (Q1021, PMG Sasria May 2026), DHET, NSFAS, SCAD (`2000–2017`), #FeesMustFall Commission, SAnews, EWN, and CWAO sources into `Data/Clean/`, preserving `Data/Raw/` read-only and quarantining synthetic simulation tables (`data_dictionary_clean.csv`).
2. **Exploratory Data Analysis (`02_Exploratory Data Analysis/`):** Audited all `34` empirical tables in `Data/Merged/` across `120` university campuses (`26` universities) and `50` TVET colleges—establishing size-normalized risk (`Fort Hare R91.86/stu`, `Ehlanzeni R282.3/stu`), bimodal academic-calendar seasonality (`Feb–Mar 38.5%`, `Sep–Oct 46.2%`), `57.1%` funding/fee grievance dominance, and Sasria's `42.4%` (`R779.6m`) non-CAT exposure to student protests.
3. **Feature Engineering (`03_feature_engineering/`):** Built `Data/Clean/Features/` enforcing zero intake/temporal leakage: Laplace-smoothed calendar weights (`12` months), unified `170`-site priors, `46,658` clean intake triage records + `39` real texts, and `20,887` consecutive campus-months (`29` normalized ratios, live backlog metrics, missingness flags, and rolling momentum).
4. **Modeling & Evaluation (`04_modeling/` & `05_model_evaluation/`):** Trained, calibrated, and audited both models for fairness across all `9` provinces, `3` university types, and `3` campus settings (`Models/`).

---

## Model Evaluation Summary

| Model | Evaluation Scope | Key Verified Metrics | Deployment Role |
| :--- | :--- | :--- | :--- |
| **Query Classifier** (`TF-IDF + LogisticRegression` + `Rule-Lexicon Fallback <0.65`) | Sandbox Chrono (`n=11,723`) & Template-Disjoint `GroupKFold`; Zero-shot Real Corpus (`n=39`) | Sandbox: **100.0% Acc / Macro-F1**<br>Real Text (`n=39`): **62.4% Macro-F1** (Rule) / **61.3% Macro-F1** (`59.0%` Acc, Hybrid; flags `46.2%` for human review) | Orders handler queues with human confirmation; retrained once Northern Cape pilot student tickets arrive |
| **Early-Warning Indicator** (`6-Driver Weighted Risk Scorecard 0–100`) | Out-of-Time Test (`2023–2026`, `n=4,431` campus-months; base rate `19.05%`) | **ROC-AUC = 0.766** \| **PR-AUC = 0.461** \| **Brier = 0.129**<br>(`High >=65`: **48.5%** damage risk in `16.7%` of months; `Med+High` catches **84.8%** of events) | Transparent Day-1 campus alert badges (`Low / Medium / High`) across Management dashboards |
| **Early-Warning ML Companions** (`L2 LogisticReg` / `HistGradientBoosting`) | Out-of-Time Test (`2023–2026`, `n=4,431`) vs. Static Prior Baseline | `L2 LogisticReg`: **0.769 ROC-AUC / 0.470 PR-AUC**<br>`HistGB`: **0.767 ROC-AUC / 0.464 PR-AUC**<br>`Static Prior`: **0.572 ROC-AUC / 0.236 PR-AUC** | Calibrated probability companion & 2-month publication-lag check (`0.704` ROC-AUC) |

---

## Working Rules

1. **Never overwrite `Data/Raw/`:** All collected/provided files remain untouched in `Data/Raw/`.
2. **All cleaned and engineered datasets go to `Data/Clean/`** (and verified empirical merges to `Data/Merged/`).
3. **Keep notebooks stage-aligned:** Follow stages `01` through `05` with documented code blocks and plain-English interpretations.
