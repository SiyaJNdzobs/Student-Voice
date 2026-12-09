# Docs Progress & Solution Design Log (`Student-Voice`)

**Project:** Student-Voice — Transparent Grievance-to-Resolution & Early-Warning Platform for South African Higher Education  
**Challenge:** DIRISA Student Datathon Challenge 2026 (*Understanding Student Protest Dynamics in South Africa*)  
**Team:** OptiMinds | Sol Plaatje University  
**Status:** Stages 1–6 Complete (Data Pipeline $\rightarrow$ EDA $\rightarrow$ Feature Engineering $\rightarrow$ Modeling $\rightarrow$ Evaluation $\rightarrow$ Streamlit `App/` & `Monitoring/`)

> **Living Document Purpose:** This README tracks empirical findings, feature engineering contracts, modeling benchmarks, and architectural decisions as we progress through the data science lifecycle. Every stage updates this document so the final update of `Proposed_Solution_final_v4.pdf` and deployed application (`App/`) remain strictly grounded in verified evidence.

---

## 1. Repository & Data Pipeline Alignment (Shortfalls Fixed)

| Area | Original Shortfall | Fix Applied |
| :--- | :--- | :--- |
| **Root `README.md` vs. actual folders** | `README.md` omitted `Data/Merged/` and listed `01_data_collection/` + `02_cleaning_and_eda/` instead of `01_data_collection and cleaning/` + `02_Exploratory Data Analysis/`. | Documented exact directory layout here and executed stage-aligned notebooks under `02_Exploratory Data Analysis/`, `03_feature_engineering/`, `04_modeling/`, and `05_model_evaluation/`. |
| **Unprocessed raw TVET college table** | `Data/Raw/tvet_protest_damage_by_college_1994_2014.csv` (31 colleges) had no cleaned or merged output. | Cleaned into `Data/Clean/tvet_protest_damage_by_college_1994_2014_analysis_2000_2026.csv` and joined 1:1 with 2014 TVET enrolment (`50` colleges) into `Data/Merged/TVET_Institutional_Context.csv` (`31` nonzero, `18` explicit zero per Q1021 note, `Tshwane North` preserved as `NaN`). |
| **Clean datasets omitted from `Data/Merged/`** | 7 verified real/reference CSVs in `Data/Clean/` were missing from `Data/Merged/`. | Promoted to `Data/Merged/`: `FMF_Protest_Timeline_2015_2016.csv`, `FMF_Financial_Policy_Consequences_2015_2017.csv`, `FMF_Student_Grievances_Demands_2015_2016.csv`, `NSFAS_Loans_Bursaries_2011_2014.csv`, `University_Labour_Disputes_2024.csv`, `SASRIA_Source_Information.csv`, and `University_Campus_Reference.csv` (`120` campuses across `26` universities). |
| **Stale handover & verification metadata** | `EDA_Handover_Summary.csv` had a hardcoded local path (`C:\Users\Admin\...`) and stale file count (`24` instead of `34`). | Re-ran verification across all **34 CSVs** in `Data/Merged/`; updated `Dataset_Integration_Register_2000_2026.csv`, `Final_Merged_Data_Verification.csv` (`8/8` checks passing), and `EDA_Handover_Summary.csv`. |
| **Synthetic simulation package in `Data/Clean/`** | `university_operations_clean.csv`, `student_grievances_clean.csv`, `protest_incidents_clean.csv`, and `sasria_claims_clean.csv` are marked *SYNTHETIC EDUCATIONAL SIMULATION* and contain uncleaned defects (`151` `UNKNOWN_CAM_xxx`/negative students, duplicate IDs, `1,000×` paid scaling anomalies). | **Excluded** from empirical `Data/Merged/`. Cleaned and filtered strictly inside `Notebooks/03_feature_engineering/` (`Data/Clean/Features/`) solely to benchmark prototype throughput, leakage safety, and pipeline calibration. |

---

## 2. Key Empirical Findings from EDA (`Student_Voice_Comprehensive_EDA.ipynb`)

1. **Temporal Coverage & Historical Data Gap (`2000–2026`):** Strong `2000–2017` baseline (`SCAD` 531 events stops in 2017; Q1021 damage `1994–2014`; DHET/NSFAS `2009–2014`; #FMF `2015–2017`), followed by a **2018–2024 longitudinal gap** with isolated snapshots (`2020–2021` repairs, `2024` labour disputes, Sasria ratios).
2. **Academic Calendar Seasonality & Escalation (`SCAD`):** Education candidates (`n=13`, `8/13` in `2015–2016`) cluster in **Feb–Mar (`38.5%`)** and **Sep–Oct (`46.2%`)**, with higher recorded escalation (`30.8%` vs. `12.0%`), damage wording (`23.1%` vs. `5.8%`), and state repression (`69.2%` vs. `21.0%`) than general conflict events.
3. **Size Normalization & `R0`/`NaN` Caution:** Normalizing Q1021 2005–2014 damage by 2014 headcount puts **University of Fort Hare (`R91.86/student`)** over 3× higher than UFS (`R28.53`), while `12/25` (`48%`) universities did not report. Across 50 TVET colleges (`702,383` students; `R9.33M` recorded damage), `Coastal` + `Umgungundlovu` represent `55.3%` and `Ehlanzeni` leads per student (`R282.3/student`), while **Northern Cape Urban (`6,231`) and Rural (`7,649`) TVETs reported `R0`** in 1994–2014 yet Northern Cape Urban experienced arson in June 2025 over delayed NSFAS payments.
4. **Concentration & Sasria Burden:** In `2015/16` (`SAnews` `R300.30M`), `NWU + UKZN + UWC` accounted for `93.1%`; in `2020–2021` (`R32.79M`), `UKZN` accounted for `83.5%`. Excluding July 2021 CAT unrest (`R32.09bn`), **higher-education protests (`2025 Fort Hare R409.6m`, `2016 #FMF R220m`, `2015 #FMF R150m` = `R779.6m`) are the #1, #2, and #3 largest non-CAT events in Sasria's loss history (`42.4%`)**.
5. **Grievance Drivers, 2026 Macro Fiscal Pressure & Public Observability Gap:** Across `21` coded demands/incidents, **Funding/NSFAS (`28.6%`)** and **Fees/Debt/Recovery (`28.6%`)** account for **57.1%**. In `2026`, this external risk has intensified as NSFAS owes South African public universities over **`R9.5 billion`** in 2026 tuition fees amid an overall budget shortfall exceeding **`R20 billion`** without Treasury bailouts, forcing delayed institutional payments. Meanwhile, in `Text_Prov_Incident_Evidence.csv` (`n=6`), **`0/6` (`0%`)** report `response_time_days` or `memo_submitted`, proving internal Stage 1–3 tracking does not exist in public sources.

---

## 3. Feature Engineering, Modeling & Evaluation Results (Stages 3–5)

### Stage 3 (`Notebooks/03_feature_engineering/Student_Voice_Feature_Engineering.ipynb`)
Exported six verified feature artifacts to `Data/Clean/Features/` with zero target leakage (`data_dictionary_clean.csv` contract enforced):
* `fe_calendar_stress_weights.csv`: Laplace-smoothed monthly SCAD multipliers (`Feb=2.40×`, `Sep/Oct=1.92×`, `May=1.44×`, off-peak floor `0.48×`).
* `fe_institution_priors.csv`: Unified **170-site** lookup (`120` university campuses across `26` universities + `50` TVET colleges) with `enrolment_size_log`, `hist_damage_per_student_zar`, and `is_unreported_or_zero_caution`.
* `fe_query_triage_real_corpus.csv` (`39` real empirical texts) & `fe_query_triage_sandbox.csv` (`46,658` deduplicated intake tickets with `"SIMULATED:"` stripped, `7` domain lexicons, `external_agency_hint`, `urgency_tone_hits`, `is_collective_grievance`, `is_repeat_grievance`, `intake_priority_score`).
* `fe_early_warning_campus_month.csv` (`20,887` consecutive campus-months × `29` size-normalized ratios, live ticket backlog rates, `avg_funding_delay_days_missing_flag`, causal 3-month rolling momentum, and `t+1`/`t+2` targets; `120` campuses).
* **Monotonic Risk Lift Verified:** Moving from lowest (Q1) to highest (Q4) stress quartiles lifts next-month damage incidence from `4.3%` $\rightarrow$ `35.3%` (`funding_delay_rate`) and `3.8%` $\rightarrow$ `35.2%` (`financial_exclusion_rate`).

### Stage 4–5 (`Student_Voice_Modeling.ipynb` & `Student_Voice_Model_Evaluation.ipynb`)
Saved production artifacts in `Models/` (`query_category_pipeline.joblib`, `query_lexicon_rules.json`, `early_warning_logreg_pipeline.joblib`, `early_warning_gb_pipeline.joblib`, `early_warning_scorecard_config.json`, `early_warning_test_predictions.csv`, `evaluation_summary.json`):

1. **Model 1 — Query-Level Classifier (`Chrono Test 2023–26` + `GroupKFold` + `Real Corpus n=39`):**
   * On the simulated sandbox (`Chrono` & template-disjoint `GroupKFold`), TF-IDF + LogisticRegression / LinearSVC reached `1.000` Macro-F1 due to fixed template phrasing.
   * **Crucial Cross-Domain Benchmark (`n=39` real texts):** `Rule Lexicon Only` achieved **`0.6237` Macro-F1 (`61.5%` Acc)** vs. sandbox-trained `TF-IDF + LogisticRegression` (`0.5378` Macro-F1). Combining TF-IDF + LR with a **`confidence < 0.65` Rule-Lexicon Fallback** raised real-corpus Macro-F1 to **`0.6127` (`59.0%` Acc)** while flagging `46.2%` of out-of-domain texts for human/SRC review.
   * **Deployment Rule:** Launch with **Domain Lexicon + TF-IDF Hybrid (`conf < 0.65` human review flag)** and retrain supervised NLP only once real **Northern Cape student-written survey/pilot tickets** are collected.

2. **Model 2 — Institution-Level Early-Warning Indicator (`Out-of-Time Test 2023–2026, n=4,431`, base rate `19.05%`):**
   * `Static Prior Baseline (History + Calendar)`: `ROC-AUC = 0.5716`, `PR-AUC = 0.2360`, `Brier = 0.2484`.
   * **`6-Driver Interpretable Weighted Risk Scorecard`:** **`ROC-AUC = 0.7663`**, **`PR-AUC = 0.4610`**, **`Brier = 0.1290`** (retaining `0.6986` ROC-AUC under a 2-month `available_date` publication lag).
   * `L2 Logistic Regression (29 features)`: `ROC-AUC = 0.7690`, `PR-AUC = 0.4697`, `Brier = 0.1289` (`0.7042` under 2-month lag).
   * `HistGradientBoosting (29 features)`: `ROC-AUC = 0.7667`, `PR-AUC = 0.4644`, `Brier = 0.1288` (`0.7034` under 2-month lag).
   * **Dashboard Tier Separation (`Scorecard 0–100`):**
     * `Low (<35)`: `40.4%` of campus-months (`7.2%` observed damage rate).
     * `Medium (35–64)`: `43.0%` of campus-months (`18.8%` observed damage rate).
     * `High (>=65)`: `16.7%` of campus-months (**`48.5%` observed damage rate**, capturing **`42.4%`** of all damage events; `Medium+High` captures **`84.8%`**).
   * **Subgroup Equity Audit:** Consistent ROC-AUC across university types (`Traditional 0.795`, `UoT 0.764`, `Comprehensive 0.741`) and campus settings (`Peri-Urban 0.795`, `Urban 0.760`, `Rural 0.746`). In `Northern Cape` (`n=150`), ROC-AUC was `0.676` (`67.3%` Med+High alert rate vs `~59.5%` nationally), confirming the pilot should monitor Northern Cape calibration closely once live SPU/TVET tickets accumulate.

---

## 4. Recommended Updates to `Proposed_Solution_final_v4.pdf` & Stage 6 `App/` Design

1. **Clarify Data Scope:** Explicitly describe `2000–2026` as an *era-segmented multi-source evidence base* (`SCAD` ends 2017) paired with a *quarantined synthetic simulation sandbox* for pipeline stress-testing until Northern Cape pilot data arrives.
2. **Deploy Transparent Hybrid Models First:** Use the **6-Driver Weighted Risk Scorecard (`0–100` $\rightarrow$ `Low/Medium/High`)** on the Management Dashboard (nearly identical accuracy to Gradient Boosting with full stakeholder explainability) and **Lexicon + TF-IDF Hybrid (`conf < 0.65` review flag)** inside Ticket Triage.
3. **Campus-Level + External Dependency Routing:** Model and display risk across all **170 verified sites** (`120` university campuses + `50` TVET colleges), with explicit **External Agency Tags (`NSFAS`, `DHET`, `Municipality`)** alongside internal handler + deputy SLAs.
4. **Learn Hub, Concerned-Party Policies & Core Sasria Contingency:** Clearly establish that Student-Voice is **not** built to stop lawful strikes; instead, it opens a transparent staff/SRC SLA accountability window to avoid avoidable escalation, defines clear governance policies for all concerned parties (**Students, SRC, Staff/Management, NSFAS/DHET, Sasria**), and keeps the firewalled **Sasria Resilience Hub** ready as insurance contingency if infrastructure destruction still occurs.

---

## 5. Next Steps Checklist

- [x] **Stage 1–2 Audit:** Fix `Data/Merged/` omissions (26 $\rightarrow$ 34 verified CSVs) and verify integrity checks.
- [x] **Stage 2 EDA:** Execute `Notebooks/02_Exploratory Data Analysis/Student_Voice_Comprehensive_EDA.ipynb`.
- [x] **Stage 3 Feature Engineering:** Execute `Notebooks/03_feature_engineering/Student_Voice_Feature_Engineering.ipynb`.
- [x] **Stage 4 Modeling:** Execute `Notebooks/04_modeling/Student_Voice_Modeling.ipynb` and save `Models/` artifacts.
- [x] **Stage 5 Model Evaluation:** Execute `Notebooks/05_model_evaluation/Student_Voice_Model_Evaluation.ipynb` and verify calibration/fairness.
- [x] **Stage 6 (`App/`, `Monitoring/` & `Docs/TEST_CASES.md`):** Built and verified the full **Student-Voice** application (`App/app.py`, `App/engine.py`, `Monitoring/monitoring_utils.py`) with strict Northern Cape pilot scoping, interactive confirmation receipts, review CSV/JSON storage & `siyajndzobs@gmail.com` routing, 1-click `← Back to Home` navigation on every sub-page, and complete QA test cases (`Docs/TEST_CASES.md`), passing all `AppTest` checks with zero exceptions.
- [ ] **Final Submission Packaging:** Update/export final presentation slides & demonstration recording for DIRISA 2026.
