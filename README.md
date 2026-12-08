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
│   ├── 01_data_collection/                # Data collection & ingestion notebooks
│   ├── 02_cleaning_and_eda/               # Iterative data cleaning & EDA
│   ├── 03_feature_engineering/            # Feature construction (NLP, temporal, institutional)
│   ├── 04_modeling/                       # Machine learning experiments & training
│   └── 05_model_evaluation/               # Validation, metrics & error analysis
├── Models/                                # Saved trained models & evaluation artifacts
├── App/                                   # Deployment (Dashboard / PWA)
├── Monitoring/                            # Monitoring & Maintenance (drift & update logs)
└── requirements.txt
```

## Working Rules

1. **Never overwrite `Data/Raw/`:** All collected/provided CSVs stay untouched in `Data/Raw/`.
2. **All cleaned/engineered datasets go to `Data/Clean/`:** Every script or notebook that transforms raw data writes its output to `Data/Clean/`.
3. **Keep notebooks stage-aligned:** Put every data collection notebook inside `Notebooks/01_data_collection/`, cleaning/EDA in `Notebooks/02_cleaning_and_eda/`, and so on.
