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
