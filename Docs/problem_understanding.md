# 1. Business / Problem Understanding

**Project:** Student-Voice — *Transparent grievance-to-resolution dashboards for South African higher education institutions.*  
**Challenge:** DIRISA Student Datathon Challenge 2026 (*Understanding Student Protest Dynamics in South Africa*) — see [`DIRISA_Student_Challenge_Brief_2026_FINAL 1.pdf`](./DIRISA_Student_Challenge_Brief_2026_FINAL%201.pdf).

## Challenge Scope & Objectives

- **Geographical Scope:** Strictly the Republic of South Africa (historical and contemporary higher education protest contexts).
- **Compulsory Objectives:**
  1. **Causes and Patterns:** Identify factors contributing to protests escalating into property destruction, and why some universities experience more frequent or severe losses than others.
  2. **Stakeholder Collaboration:** Explore how students, SRCs, university management, and Sasria can collaboratively identify and mitigate risks without undermining students' right to peaceful protest.
- **Optional Objectives (choose 1 per category):**
  3. **Prevention OR Early Intervention:** Practical measures to address student grievances, prevent escalation, and minimize property damage.
  4. **Education OR Awareness:** Educating students on responsible protesting and the financial, academic, and social consequences of property destruction.

## Raw Data Inventory (`Data/Raw/`)

All 24 raw CSV files in `Data/Raw/` must remain **read-only**. Cleaned and joined outputs should be written to `Data/Clean/`.

- **Master Dictionary:** `00_data_dictionary.csv`
- **SCAD South Africa:** `SCAD_OPs_South_Africa.csv`, `SCAD_South_Africa_Data_Dictionary.csv`, `SCAD_South_Africa_Education_Candidates.csv`, `SCAD_South_Africa_Events.csv`
- **Curated Incident Provenance:** `text_Data_Prov.csv`
- **DHET Enrolment & NSFAS:** `public_hei_enrolment_2014_by_institution.csv`, `public_hei_first_time_undergraduates_2009_2014.csv`, `public_tvet_colleges_enrolment_2014_by_college.csv`, `nsfas_loans_bursaries_2011_2014.csv`
- **Damage, Repair & Cross-Source Registry:** `university_protest_damage_by_institution_2005_2014.csv`, `university_protest_damage_by_year_2005_2014.csv`, `tvet_protest_damage_by_college_1994_2014.csv`, `tvet_protest_damage_by_year_1994_2014.csv`, `derived_university_damage_per_student_2005_2014.csv`, `university_vandalism_repair_costs_2020_2021.csv`, `reported_damage_estimates_cross_source_registry.csv`
- **#FeesMustFall & Grievances:** `fmf_protest_timeline_2015_2016.csv`, `fmf_financial_and_policy_consequences_2015_2017.csv`, `student_grievances_and_demands_2015_2016.csv`
- **Sasria & Escalation Context:** `sasria_event_loss_history_1994_2025.csv`, `sasria_loss_ratio_history_2013_2026.csv`, `escalation_ladder_reference_and_mapping.csv`, `university_related_labour_disputes_2024.csv`
