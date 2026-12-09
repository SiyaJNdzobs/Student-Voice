# Student-Voice

**Making campus communication transparent, spotting student frustration early, and protecting South African higher-education institutions.**  
*(DIRISA Student Datathon Challenge 2026 — Team OptiMinds, Sol Plaatje University)*

**Live App:** [Launch Student Voice Platform](https://studentvoice.streamlit.app/)

---

## What Student Voice Does (In Plain Language)

When students have urgent concerns—like delayed NSFAS allowances, historic fee debt blocking registration, or broken residence facilities—their complaints are often scattered across emails, letters, and ad-hoc meetings with no clear tracking or response deadline. When issues go unanswered for weeks, frustration escalates into campus shutdowns and costly property damage.

**Student Voice** gives students, SRCs, university/TVET management, and Sasria one shared, transparent workspace built on two challenge pillars (**Early Intervention** and **Education**), while fully protecting students' constitutional right to lawful, peaceful protest:

1. **Public Overview (`Landing Page`):** Shows the real `2000–2026` history of campus infrastructure damage across South Africa, when protests happen during the academic year (`Feb–Mar` registration and `Sep–Oct` pre-exam periods), and the main causes behind them (`57.1%` come from funding/NSFAS delays and fee/debt disputes).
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
├── Docs/                 # Challenge brief, Proposed_Solution (.md/.pdf), living README & data notes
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

## Team OptiMinds (Sol Plaatje University)

| Team Member | GitHub Profile | Program |
| :--- | :--- | :--- |
| Siyabonga José Ndzobondzobo | [SiyaJNdzobs](https://github.com/SiyaJNdzobs) | ICT |
| Lehlogonolo Mothibi | [LEHLOGONOLO09](https://github.com/LEHLOGONOLO09) | Computer Science |
| Machuene Des Rakobela | [Des-star-droid](https://github.com/Des-star-droid) | ICT |
| Seraphine Mutwambaka Bharula | [Starfire-star](https://github.com/Starfire-star) | Computer Science |
| Simamkele Jokose | [Princess24-maker](https://github.com/Princess24-maker) | ICT |
| Jodeane Kyle Bee | [Jodeane](https://github.com/Jodeane) | — |
