# Student-Voice

**An early intervention and Education on Protest Dynamics education platform for South African higher education institutions.**

Developed by **Team OptiMinds, Sol Plaatje University**, for the **DIRISA Student Datathon Challenge 2026**.

Student-Voice focuses on two challenge pillars: **Early Intervention** and **Education**. It also incorporates Sasria's role in institutional resilience and the financial risks associated with damage to public and educational infrastructure.

**Live Application:** Local setup available; cloud deployment link pending.

---

## 1. About the Project

Student-Voice helps students, Student Representative Councils (SRCs), and university management address grievances before they escalate into serious conflict or disruptive protests.

It provides a central platform where students can submit queries and petitions, track their progress, and understand how their concerns are handled. SRCs and university staff can manage reports, monitor response times, identify recurring problems, and prioritise unresolved issues.

The platform also educates the university community about grievance procedures, lawful and peaceful protest, and the potential consequences of infrastructure damage. These consequences may include financial losses, damaged facilities, interrupted classes, postponed examinations, and disruptions to academic activities.

Student-Voice supports students' right to lawful, peaceful protest. Its purpose is not to prevent or monitor students for participating in protests, but to help institutions respond to grievances earlier, improve accountability, and reduce the risk of avoidable damage and disruption.

## 2. Key Features

### National Overview

- Presents a historical overview of infrastructure damage and student protests in higher education from 2000 to 2026.
- Highlights academic-calendar periods associated with increased protest activity.
- Displays common grievance drivers, including funding and student fees, which account for 57.1% of the coded grievances analysed.
- Provides context on Sasria's role in covering qualifying special risks.

### Student Portal

- Submit individual queries and collective petitions.
- Track the progress of submitted complaints.
- View estimated service-level agreement (SLA) timelines.
- Understand how queries are categorised and routed.
- Request a review when an automated classification is incorrect.
- Identify matters that may require external organisations, such as NSFAS, DHET, or municipalities.

### SRC and Handler Queue

- Organises incoming grievances for review and resolution.
- Prioritises cases according to urgency, response deadlines, and repeated or collective concerns.
- Highlights delays and issues requiring external intervention.
- Records confirmed handler corrections to improve monitoring and future classification.

### Management Dashboard

- Provides campus-level early-warning indicators.
- Classifies risk into Low, Medium, and High categories.
- Allows users to explore simulated changes in risk conditions.
- Presents an institutional resilience section covering Sasria-related risk information, separate from student grievance records.

### Learn Hub and Transparency

- Explains the grievance submission and resolution process.
- Provides information about response times and escalation procedures.
- Educates students about lawful, peaceful protest and relevant rights.
- Presents evidence on the financial and academic consequences of infrastructure damage.

---

## 3. Model Evaluation Results

Student-Voice uses a query classification model to assist with grievance routing and an early-warning system to help institutions identify periods of elevated infrastructure-damage risk.

The reported results below come from the project's documented model evaluations.

### Query Classification Model

**Model:** TF-IDF with Logistic Regression and a rule-based fallback.

| Evaluation                                 | Result |
| ------------------------------------------ | -----: |
| Sandbox accuracy                           | 100.0% |
| Sandbox Macro-F1                           | 100.0% |
| Real-text Rule-based Macro-F1 (39 records) |  62.4% |
| Real-text Hybrid Macro-F1 (39 records)     |  61.3% |
| Real-text Hybrid accuracy                  |  59.0% |
| Real-text cases flagged for human review   |  46.2% |

The sandbox results demonstrate performance on the controlled test data, while the real-text results provide a more realistic indication of performance on the limited available sample.

The system flags lower-confidence classifications for human review rather than relying entirely on automated decisions. Further evaluation and retraining are planned as real student queries become available.

### Early-Warning Risk Model

**Model:** Six-driver weighted risk scorecard, producing a risk score from 0 to 100.

| Evaluation metric                                              | Result |
| -------------------------------------------------------------- | -----: |
| ROC-AUC                                                        |  0.766 |
| PR-AUC                                                         |  0.461 |
| Brier score                                                    |  0.129 |
| High-risk months with observed damage                          |  48.5% |
| Share of months classified as High risk                        |  16.7% |
| Events identified by Medium- and High-risk categories combined |  84.8% |

**Evaluation scope:** Out-of-time test covering 2023–2026, with 4,431 campus-month records and a 19.05% event base rate.

The scorecard provides an interpretable risk indicator for university management. It identifies periods requiring closer attention without claiming that a protest or infrastructure-damage event will necessarily occur.

### Additional Early-Warning Models

The project also evaluated machine-learning models against a static-prior baseline.

| Model                  | ROC-AUC | PR-AUC |
| ---------------------- | ------: | -----: |
| L2 Logistic Regression |   0.769 |  0.470 |
| HistGradientBoosting   |   0.767 |  0.464 |
| Static Prior Baseline  |   0.572 |  0.236 |

An additional evaluation accounting for a two-month publication delay achieved a ROC-AUC of 0.704.

These comparisons indicate that the machine-learning models provide stronger discrimination between event and non-event periods than the static-prior baseline on the evaluated data.

**Important:** These are evaluation results, not guarantees of future performance. The real-text classification sample is small, and performance should be reassessed as more representative student-submitted data becomes available.
**Making campus communication transparent, spotting student frustration early, and protecting South African higher-education institutions.**  
*(DIRISA Student Datathon Challenge 2026 — Team OptiMinds, Sol Plaatje University)*

**Live App:** [Launch Student Voice Platform](https://studentvoice.streamlit.app/)

---

## What Student Voice Does (In Plain Language)

When students have urgent concerns—like delayed NSFAS allowances, historic fee debt blocking registration, or broken residence facilities—their complaints are often scattered across emails, letters, and ad-hoc meetings with no clear tracking or response deadline. When issues go unanswered for weeks, frustration escalates into campus shutdowns and costly property damage.

**Student Voice** does **not** exist to stop or suppress lawful student strikes. Instead, when **university staff or SRC responses are delayed**, it opens a transparent **early-intervention window** to resolve bottlenecks before tension turns into campus shutdowns and damage—while building **contingency via insurance through Sasria** in case protests occur and damage infrastructure or property, and enforcing clear policies across all concerned parties (**Students**, **SRC**, **Staff & Management**, **NSFAS/DHET**, and **Sasria**):

1. **Public Overview (`Landing Page`):** Shows the real `2000–2026` history of campus infrastructure damage across South Africa, when protests happen during the academic year (`Feb–Mar` registration and `Sep–Oct` pre-exam periods), and the main causes behind them (`57.1%` come from funding/NSFAS delays and fee/debt disputes—a critical blind spot in **2026** as NSFAS owes public universities over `R9.5 billion` in unpaid tuition fees amid a `>R20 billion` budget shortfall that forces delayed final payments to campuses).
2. **Student Portal (Northern Cape Pilot):** Students across Sol Plaatje University, Northern Cape Urban TVET College, Northern Cape Rural TVET College, and UNISA Kimberley can submit a private query or start/sign a group petition. Submitting gives an immediate **Confirmation Receipt** with a ticket number, exact response SLA deadline, named SRC portfolio officer, and School Management deputy—plus an interactive status tracker.
3. **SRC & Handler Queue (Northern Cape Pilot):** Orders open Northern Cape tickets by urgency and days unanswered (automatically flagging overdue issues ≥7 days old) so SRCs and Student Affairs resolve bottlenecks early and log any category corrections.
4. **Management Early-Warning Dashboard & Core Sasria Resilience Hub:** Shows each pilot campus's **Low / Medium / High** Escalation Pressure score (`0–100`) driven by live ticket backlogs, funding delays, exclusions, and calendar timing—helping management act early. It also includes an isolated **Sasria Resilience Hub** for institutional risk offices to review special-risk exposure and cover readiness (**student grievance details never reach Sasria, insurers, or campus security**).
5. **Learn Hub & Platform Reviews:** Plain-language guides on how to log complaints, expected turnaround times, peaceful protest rights, verified #FMF / 2020–21 repair costs, and an interactive **Platform Reviews** board for Northern Cape pilot user feedback.

---

## Model Performance Summary

Every model in `Models/` was built to support people (never replace human judgment) and tested on strict out-of-time and cross-domain checks:

* **Query Routing Model (`TF-IDF + Logistic Regression` + `Keyword Rule Fallback`):**
  * **100.0% accuracy / Macro-F1** on clean structured intake benchmarks (`11,723` chronological test tickets and 5-fold template-disjoint tests).
  * **62.4% Macro-F1** (Rule baseline) / **61.3% Macro-F1** (`59.0%` accuracy, Hybrid) when tested zero-shot on `39` real historical protest and policy texts—automatically flagging `46.2%` of uncertain cases (`confidence < 0.65`) for human handler confirmation until live Northern Cape pilot student queries are collected.
* **Campus Early-Warning Indicator (`6-Driver Weighted Risk Scorecard`):**
  * **0.766 ROC-AUC (`0.461` PR-AUC)** on out-of-time testing across `2023–2026` (`4,431` campus-months), matching `L2 Logistic Regression` (**0.769 ROC-AUC**) and `HistGradientBoosting` (**0.767 ROC-AUC**), and far outperforming a model using static history alone (**0.572 ROC-AUC**).
  * Campus-months scored as **High Risk (`>=65`)** had a **48.5%** next-month damage rate (concentrating **42.4%** of all damage events inside just **16.7%** of campus-months). Combined **Medium + High** alerts catch **84.8%** of property-damage events.

---

## How the Project Was Built (`Data → Notebooks → App`)

1. **Data Collection & Cleaning (`Notebooks/01_data_collection and cleaning/`):** Collected parliamentary replies (`Q1021`), DHET enrolment & NSFAS reports, SCAD conflict events (`2000–2017`), Commission of Inquiry `#FeesMustFall` records, Sasria special-risk histories (`1994–2026`), and news/labour records into `Data/Clean/`, while keeping `Data/Raw/` untouched.
2. **Exploratory Data Analysis (`Notebooks/02_Exploratory Data Analysis/`):** Analyzed all `34` verified tables in `Data/Merged/` across `120` university campuses (`26` universities) and `50` TVET colleges—proving why losses must be normalized per student and why external NSFAS delays must be tracked separately.
3. **Feature Engineering (`Notebooks/03_feature_engineering/`):** Built clean, zero-leakage feature tables in `Data/Clean/Features/` covering `170` higher-education sites, `12` calendar stress weights, `46,658` intake tickets, and `20,887` campus-month records.
4. **Modeling & Evaluation (`Notebooks/04_modeling/` & `05_model_evaluation/`):** Trained, calibrated, and audited models across all `9` South African provinces and campus types, saving production artifacts in `Models/`.
5. **App & Monitoring (`App/` & `Monitoring/`):** Deployed the interactive Streamlit platform (`App/app.py`, `App/engine.py`) with de-identified correction and drift logging (`Monitoring/`).

---

## Project Structure

```text
Student-Voice/
├── App/                  # Live Streamlit web app (app.py, engine.py, data/pilot_tickets.json & platform_reviews.json)
├── Data/
│   ├── Raw/              # Original source datasets (read-only, 38 files)
│   ├── Clean/            # Cleaned tables (40 CSVs) & engineered Features/ (6 CSVs)
│   └── Merged/           # 34 verified empirical & reference CSVs used in EDA
├── Docs/                 # Challenge brief, Proposed_Solution (.md/.pdf), problem_understanding.md, TEST_CASES.md & living README
├── Models/               # Saved classification & early-warning pipelines + evaluation_summary.json
├── Monitoring/           # Handler correction logs & model drift audit utilities
├── Notebooks/            # Step-by-step documented notebooks (Stages 01 to 05)
└── requirements.txt      # Pinned dependencies for Streamlit Cloud deployment
```

### Run Locally
```bash
pip install -r requirements.txt
streamlit run App/app.py
```

---

## 4. Project Structure

```text
Student-Voice/
├── Docs/
│   ├── DIRISA_Student_Challenge_Brief_2026_FINAL 1.pdf
│   ├── Proposed_Solution.md
│   ├── Proposed_Solution.pdf
│   ├── problem_understanding.md
│   └── README.md
├── Data/
│   ├── Raw/
│   ├── Clean/
│   └── Merged/
├── Notebooks/
│   ├── 01_data_collection and cleaning/
│   ├── 02_Exploratory Data Analysis/
│   ├── 03_feature_engineering/
│   ├── 04_modeling/
│   └── 05_model_evaluation/
├── Models/
├── App/
├── Monitoring/
└── requirements.txt
```

### Folder Guide

- **Docs/** — Challenge brief, project documentation, problem understanding, and proposed solution.
- **Data/Raw/** — Original collected and provided datasets.
- **Data/Clean/** — Cleaned datasets and engineered features.
- **Data/Merged/** — Combined datasets prepared for analysis.
- **Notebooks/** — Notebooks covering data preparation, exploratory data analysis, feature engineering, modelling, and evaluation.
- **Models/** — Saved models, risk scorecard configuration, and evaluation results.
- **App/** — Streamlit application and supporting application logic.
- **Monitoring/** — Logs used to monitor corrections, model performance, and potential retraining needs.

---

## 5. Data and Modelling Workflow

The project follows five documented data and modelling stages:

1. **Data Collection and Cleaning** — Gather relevant data from public and institutional sources and prepare it for analysis.
2. **Exploratory Data Analysis** — Examine grievance patterns, protest trends, institutional characteristics, and infrastructure-damage risks.
3. **Feature Engineering** — Prepare the variables required for grievance classification and early-warning modelling.
4. **Modelling** — Develop the query classification and early-warning models.
5. **Model Evaluation** — Assess model performance using separate evaluation data and compare alternative approaches.

The Streamlit application brings these outputs together in a single platform for students, SRCs, handlers, and university management.

---

## 6. Run the Application Locally

### Requirements

- Python installed on your computer.
- The project repository downloaded or cloned.
- Dependencies listed in `requirements.txt`.

### Installation

Open a terminal in the project root directory and run:

```bash
pip install -r requirements.txt
```

### Launch

```bash
streamlit run App/app.py
```

Streamlit will provide a local URL where you can open the application in your browser.

---

## 7. Project Working Principles

1. **Protect original data:** Never overwrite files in `Data/Raw/`.
2. **Keep data organised:** Store cleaned and engineered datasets in `Data/Clean/` and verified combined datasets in `Data/Merged/`.
3. **Preserve the project structure:** Keep the existing folder names and stage numbering unchanged.
4. **Prioritise transparency:** Make grievance handling, routing, and risk indicators understandable to users.
5. **Keep humans involved:** Automated classifications support staff decisions rather than replacing human review.
6. **Respect student rights:** Support lawful, peaceful protest and focus on resolving grievances before they escalate.
7. **Evaluate responsibly:** Report model limitations alongside performance metrics and reassess results as new data becomes available.

---

## 8. Project Objective

Student-Voice aims to help South African higher education institutions move from reactive grievance management towards earlier intervention, transparent resolution, and better-informed institutional risk management.

By connecting students, SRCs, university management, and relevant resilience stakeholders through one platform, the project seeks to improve accountability, address student concerns sooner, and reduce avoidable disruption to learning and educational infrastructure.
## Team OptiMinds (Sol Plaatje University)

| Team Member | GitHub Profile | Program |
| :--- | :--- | :--- |
| Siyabonga José Ndzobondzobo | [SiyaJNdzobs](https://github.com/SiyaJNdzobs) | ICT |
| Lehlogonolo Mothibi | [LEHLOGONOLO09](https://github.com/LEHLOGONOLO09) | Computer Science |
| Machuene Des Rakobela | [Des-star-droid](https://github.com/Des-star-droid) | ICT |
| Seraphine Mutwambaka Bharula | [Starfire-star](https://github.com/Starfire-star) | Computer Science |
| Simamkele Jokose | [Princess24-maker](https://github.com/Princess24-maker) | ICT |
| Jodeane Kyle Bee | [Jodeane](https://github.com/Jodeane) | ICT |
