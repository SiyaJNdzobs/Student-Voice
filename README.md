# Student-Voice

Transparent grievance-to-resolution dashboards for South African higher education institutions (DIRISA Student Datathon Challenge 2026).

## Project Structure (End-to-End Workflow)

```text
Student-Voice/
├── Docs/                                  # 1. Business / Problem Understanding & Challenge Brief
│   ├── DIRISA_Student_Challenge_Brief_2026_FINAL 1.pdf
│   └── problem_understanding.md
├── Data/
│   ├── Raw/                               # 2. All collected & provided raw datasets (read-only)
│   └── Clean/                             # 3–4. Cleaned & feature-ready datasets from Data/Raw/
├── Notebooks/                             # End-to-end notebooks organized by lifecycle stage
│   ├── 01_problem_understanding/          # Initial data audit & problem framing
│   ├── 02_data_collection/                # Data collection & ingestion notebooks
│   ├── 03_cleaning_and_eda/               # Iterative data cleaning & EDA
│   ├── 04_feature_engineering/            # Feature construction (NLP, temporal, institutional)
│   ├── 05_modeling/                       # Machine learning experiments & training
│   └── 06_model_evaluation/               # Validation, metrics & error analysis
├── Src/                                   # Reusable Python modules (data, features, models)
├── Models/                                # Saved trained models & evaluation artifacts
├── App/                                   # 7. Deployment (Dashboard / PWA)
├── Monitoring/                            # 8. Monitoring & Maintenance (drift & update logs)
└── requirements.txt
```

## Working Rules

1. **Never overwrite `Data/Raw/`:** All collected/provided CSVs stay untouched in `Data/Raw/`.
2. **All cleaned/engineered datasets go to `Data/Clean/`:** Every script or notebook that transforms raw data writes its output to `Data/Clean/`.
3. **Keep notebooks stage-aligned:** Put every data collection notebook inside `Notebooks/02_data_collection/`, cleaning/EDA in `Notebooks/03_cleaning_and_eda/`, and so on.
4. **Promote reusable logic to `Src/`:** Move shared parsing, cleaning, and modeling helpers into `Src/` so notebooks and `App/` stay clean and reproducible.
