# Docs Progress & Solution Design Log (`Student-Voice`)

**Project:** Student-Voice — Transparent Grievance-to-Resolution & Early-Warning Platform for South African Higher Education  
**Challenge:** DIRISA Student Datathon Challenge 2026 (*Understanding Student Protest Dynamics in South Africa*)  
**Team:** OptiMinds | Sol Plaatje University  
**Status:** Stage 2 Complete — Data Integration Audit Fixed & Comprehensive EDA Executed (`Notebooks/02_Exploratory Data Analysis/Student_Voice_Comprehensive_EDA.ipynb`)

> **Living Document Purpose:** This README tracks empirical findings, repository/data corrections, and architectural decisions as we progress through the data science lifecycle. Every stage updates this document so the final update of `Proposed_Solution_final_v4.pdf`, ML models (`Models/`), and deployed application (`App/`) remain strictly grounded in verified evidence.

---

## 1. Repository & Data Pipeline Alignment (Shortfalls Fixed)

During the EDA audit, several discrepancies between `README.md`, `Data/Raw/`, `Data/Clean/`, and `Data/Merged/` were identified and resolved:

| Area | Original Shortfall | Fix Applied |
| :--- | :--- | :--- |
| **Root `README.md` vs. actual folders** | `README.md` omitted `Data/Merged/` and listed `01_data_collection/` + `02_cleaning_and_eda/` instead of `01_data_collection and cleaning/` + `02_Exploratory Data Analysis/`. | Documented exact directory layout here and aligned EDA execution under `Notebooks/02_Exploratory Data Analysis/Student_Voice_Comprehensive_EDA.ipynb`. |
| **Unprocessed raw TVET college table** | `Data/Raw/tvet_protest_damage_by_college_1994_2014.csv` (31 colleges) had no cleaned or merged counterpart. | Cleaned into `Data/Clean/tvet_protest_damage_by_college_1994_2014_analysis_2000_2026.csv` and joined 1:1 with 2014 TVET enrolment (`50` colleges) into `Data/Merged/TVET_Institutional_Context.csv` (31 nonzero, 18 explicit zero per Q1021 note, `Tshwane North` preserved as `NaN`). |
| **Clean datasets omitted from `Data/Merged/`** | 7 verified real/reference CSVs in `Data/Clean/` were missing from `Data/Merged/` (including `nsfas_loans_bursaries` and `university_related_labour_disputes_2024`, even though they were registered). | Promoted to `Data/Merged/`: `FMF_Protest_Timeline_2015_2016.csv`, `FMF_Financial_Policy_Consequences_2015_2017.csv`, `FMF_Student_Grievances_Demands_2015_2016.csv`, `NSFAS_Loans_Bursaries_2011_2014.csv`, `University_Labour_Disputes_2024.csv`, `SASRIA_Source_Information.csv`, and `University_Campus_Reference.csv` (`120` verified campuses across `26` universities). |
| **Stale handover & verification metadata** | `EDA_Handover_Summary.csv` had a hardcoded local path (`C:\Users\Admin\...`) and stale file count (`24` instead of `34`). | Re-ran verification across all **34 CSVs** in `Data/Merged/`; updated `Dataset_Integration_Register_2000_2026.csv`, `Final_Merged_Data_Verification.csv`, and `EDA_Handover_Summary.csv` (8/8 checks passing). |
| **Synthetic simulation package in `Data/Clean/`** | `university_operations_clean.csv`, `student_grievances_clean.csv`, `protest_incidents_clean.csv`, and `sasria_claims_clean.csv` are explicitly marked *SYNTHETIC EDUCATIONAL SIMULATION* in `data_dictionary_clean.csv` and still contain uncleaned defects (151 `UNKNOWN_CAM_xxx` / negative students, 311 duplicate grievance IDs, 500 duplicate event IDs, 539 1,000× paid scaling anomalies). | **Intentionally excluded** from empirical `Data/Merged/` to protect scientific integrity. Retained in `Data/Clean/` strictly as an optional sandbox schema reference for UI load testing once cleaned. |
| **Local Git sync note** | Local `Docs/` on this machine was at commit `d78ec57` (missing `Proposed_Solution_final_v4.pdf` from `origin/main` `99358e1`). | Inspected `Proposed_Solution_final_v4.pdf` directly from `origin/main` and aligned all EDA checks against its claims. |

---

## 2. Key Empirical Findings from EDA (`Student_Voice_Comprehensive_EDA.ipynb`)

All 34 verified datasets in `Data/Merged/` were analyzed at their native grain:

1. **Temporal Coverage & Historical Data Gap (`2000–2026`):**
   * Strong baseline coverage exists from `2000–2017` (`SCAD`: 531 events across 2000–2017; `Q1021` TVET 2000–2014 & University 2005–2014; DHET enrolment 2009–2014; NSFAS 2011–2014; #FeesMustFall 2015–2017).
   * However, `SCAD` stops in **2017**, leaving a **2018–2024 longitudinal gap** bridged only by snapshots (2020–2021 repair costs, 2024 labour disputes, Sasria annual ratios) and sparse recent incident coding (`Text_Prov_Incident_Evidence.csv`, `n=6`).
2. **Academic Calendar Seasonality & Higher Escalation Risk (`SCAD`):**
   * Only `13/531` (`2.4%`) SCAD events are screened education candidates, with **8/13 (`61.5%`)** occurring in `2015–2016`.
   * Education events cluster around **Feb–Mar (`38.5%`)** (registration, NSFAS payouts, accommodation) and **Sep–Oct (`46.2%`)** (fee announcements, financial clearance, pre-exams), and exhibit higher recorded escalation (`30.8%` vs. `12.0%`), damage wording (`23.1%` vs. `5.8%`), and state repression (`69.2%` vs. `21.0%`) than general SCAD events.
3. **Why Size Normalization Matters & Why `R0`/`NaN` Never Guarantees Safety:**
   * **Universities (`2005–2014` Q1021):** Normalizing by 2014 headcount highlights **University of Fort Hare (`R91.86/student`)** as >3× higher risk than `UFS` (`R28.53`), `MUT` (`R21.97`), and `UKZN` (`R16.64`). Critically, **12/25 (`48%`)** universities did not report in Q1021, and 6 that reported `R0` (e.g., `UCT`, `UJ`, `Wits`) later saw major `#FeesMustFall` damage.
   * **TVET Colleges (`50` colleges, `702,383` students in 2014):** Recorded 1994–2014 damage totals **R9.33M**, led in raw cost by `Coastal` (`R2.66M`) + `Umgungundlovu` (`R2.51M`) (`55.3%` combined) and per-student by `Ehlanzeni` (`R282.3/student`). Both **Northern Cape Urban TVET** (`6,231` students) and **Northern Cape Rural TVET** (`7,649` students) reported `R0` in 1994–2014—yet Northern Cape Urban TVET suffered arson in June 2025 due to delayed NSFAS payments.
4. **Extreme Loss Concentration & Macro Fiscal Multiplier:**
   * In `2015/16` (`SAnews`, `R300.30M` across 14 quantified universities), `North-West` (`R151.0m`), `KZN` (`R82.0m`), and `UWC` (`R46.5m`) accounted for **93.1%**. In `2020–2021` (`R32.79M` total), `UKZN` alone accounted for **83.5%** (`R27.39M`).
   * Macro `#FMF` policy costs (`FMF_Financial_Policy_Consequences_2015_2017.csv`) dwarfed physical damage: `R2.33bn` (0% fee freeze), `R2.54bn` (2013–15 NSFAS shortfall), `R16.20bn` (MTEF reprioritization).
   * Cross-source damage registries (`Reported_Damage_Estimates_Registry.csv`) contain overlapping ranges (`R300m`–`R786m` for FMF; `R250m`–`R500m` vs. `R300m` vs. `R409.6m` for Fort Hare 2025), requiring strict source provenance in any dashboard.
5. **Sasria's Direct Financial Stake (`1994–2026`):**
   * Excluding the July 2021 civil unrest CAT event (`R32.09bn`; `1,030%` total loss ratio), the **#1, #2, and #3 largest non-CAT events** in Sasria's major loss history are all higher-education student protests: **2025 Fort Hare (`R409.6m`)**, **2016 #FMF (`R220.0m`)**, and **2015 #FMF (`R150.0m`)**—totaling **R779.6m (`42.4%` of all non-CAT major losses)**.
6. **Grievance Drivers & The Public Observability Gap:**
   * Across `21` coded demands/incidents (`FMF Demands`, `Text_Prov`, `EWN CPUT`), **Funding / NSFAS Delays (`28.6%`)** and **Fees / Debt / Financial Recovery (`28.6%`)** represent **57.1%** of triggers.
   * In `Text_Prov_Incident_Evidence.csv` (`n=6`), **0/6 (`0%`)** records contain `response_time_days` or `memo_submitted`, proving that internal Stage 1–3 grievance tracking does not exist in public data and must be captured directly by the Student-Voice platform.

---

## 3. Updates Recommended for `Proposed_Solution_final_v4.pdf` & Downstream Design

Based on what the data actually supports, the next revision of the Proposed Solution and technical implementation should incorporate five empirical adjustments:

1. **Clarify the 2000–2026 Training Data Reality:** State transparently that `2000–2026` is an *era-segmented multi-source evidence base* (`SCAD` ends in 2017; `2018–2024` lacks continuous campus-month series), **not** a uniform supervised ML training table linking internal grievances to protests.
2. **Campus-Level & Sector-Dual Architecture:** Track tickets at the **campus** level (`120` verified university campuses across `26` universities + `50` TVET colleges), explicitly covering Northern Cape's **4 university sites** (`Sol Plaatje` North/Central/South + `UNISA Kimberley`) and **2 TVET colleges** (`NC Urban` + `NC Rural`).
3. **Query-Level Triage Model (Stage `03`–`04`):**
   * Start with a **deterministic taxonomy + lightweight TF-IDF / rule-hybrid baseline** seeded from the 7 verified grievance categories (`Funding/NSFAS`, `Fees/Debt/Recovery`, `Accommodation`, `Academic Access`, `Transformation/Curriculum`, `Governance/Communication`, `Safety/Facilities`) plus SLA rules (days unanswered, repeat count, petition signatures).
   * Reserve transformer/supervised retraining strictly for **student-written pilot text** collected from Northern Cape Microsoft Forms and live pilot tickets (never train student-facing classifiers solely on news articles).
4. **Institution-Level Early-Warning Indicator (Stage `03`–`04`):**
   * Implement as an **interpretable, weighted Risk Scorecard (`Low / Medium / High Escalation Pressure`)** rather than an overfitted black-box classifier.
   * Weight **live operational signals** (unresolved ticket backlog, median days open, external NSFAS delay flags, accommodation deficit) alongside **academic calendar windows** (`Feb–Mar`, `Sep–Oct`), because historical `R0` damage does not prevent future escalation.
5. **External Agency Tagging & Privacy-Preserving Hubs (`App/`):**
   * Every ticket must support an **External Dependency tag (`NSFAS`, `DHET`, `Municipality`)** alongside internal handler + deputy assignment, preventing unfair escalation blame when root causes sit outside the campus.
   * Maintain strict data separation: the **Learn Hub** cites verified financial/academic consequences while upholding peaceful protest rights; the optional institution-only **Sasria Hub** never accesses student or aggregated grievance records.

---

## 4. Next Steps Checklist

- [x] **Stage 1–2 Audit:** Fix `Data/Merged/` omissions (26 $\rightarrow$ 34 verified CSVs) and verify integrity checks.
- [x] **Stage 2 EDA:** Execute `Notebooks/02_Exploratory Data Analysis/Student_Voice_Comprehensive_EDA.ipynb`.
- [ ] **Stage 3 (`Notebooks/03_feature_engineering/`):** Build canonical campus/institution dimension tables, calendar stress indicators, grievance taxonomy encoder, and risk-scorecard feature definitions (keeping synthetic sandbox tables strictly separate).
- [ ] **Stage 4–5 (`Notebooks/04_modeling/` & `05_model_evaluation/`):** Implement and validate the Query-Level Triage baseline + Early-Warning Risk Scorecard (with clear calibration, error analysis, and synthetic vs. pilot validation protocol).
- [ ] **Stage 6 (`App/`):** Build the interactive **Student-Voice** prototype (Student Portal, SRC Tracker, Management Early-Warning Dashboard, Learn Hub, Institution-Only Sasria Hub) informed directly by validated features and workflows.
- [ ] **Final Documentation:** Update `Proposed_Solution_final_v4.pdf` $\rightarrow$ final Technical Report & Presentation deliverables for DIRISA 2026.
