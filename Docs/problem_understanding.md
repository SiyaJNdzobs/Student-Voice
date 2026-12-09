# 1. Business & Data Understanding

**Project:** Student-Voice — *Transparent grievance-to-resolution, early-warning, and risk-education platform for South African higher education institutions.*  
**Challenge:** DIRISA Student Datathon Challenge 2026 (*Understanding Student Protest Dynamics in South Africa*) — rooted in [`DIRISA_Student_Challenge_Brief_2026_FINAL 1.pdf`](./DIRISA_Student_Challenge_Brief_2026_FINAL%201.pdf).  
**Team:** OptiMinds | Sol Plaatje University

---

## Challenge Scope & Opted Objectives

* **Geographical & Institutional Scope:** Strictly the Republic of South Africa (`2000–2026` historical and contemporary higher-education context covering `26` public universities / `120` campuses and `50` public TVET colleges).
* **Compulsory Objectives:**
  1. **Causes and Patterns:** Identify triggers behind protest escalation into property damage (notably NSFAS payment delays, fee/debt exclusion, and unacknowledged grievances) and explain why per-student losses vary across institutions. In **2026**, systemic funding pressure has intensified acutely: NSFAS owes South African public universities over **`R9.5 billion`** in outstanding 2026 tuition fees while facing an overall budget shortfall exceeding **`R20 billion`** without National Treasury bailouts, forcing delayed final institutional payments. Because these bottlenecks sit outside individual campuses, **Student-Voice** explicitly separates **External Agency (`NSFAS` / `DHET`)** dependencies from internal campus responsiveness.
  2. **Stakeholder Collaboration & Non-Punitive Mandate:** Connect students, SRCs, university/TVET staff & management, and **Sasria** (as a core stakeholder pillar). **Student-Voice is NOT built to stop or suppress lawful strikes or protests:** protesting is a constitutional right. Instead, when **university staff or SRC responses delay** and unrest threatens infrastructure damage, Student-Voice opens a **transparent early-intervention and accountability window** to prevent avoidable escalation—while establishing **financial contingency via Sasria insurance** in case protests still occur and destroy infrastructure or property.
* **Opted Challenge Pillars:**
  3. **Early Intervention:** Transparent ticketing workflows, SLA escalation rules, external-agency tagging (`NSFAS`/`DHET`), and an interpretable campus Early-Warning Risk Scorecard (`Low / Medium / High`).
  4. **Education:** A dedicated **Learn Hub** explaining grievance channels, expected timelines, peaceful protest protections, and the verified financial/academic consequences of property damage.

---

## Verified Data Pipeline & Actual Inventory

All `38` files in `Data/Raw/` remain strictly **read-only**. Cleaned datasets (`40` CSVs) and engineered feature matrices (`Data/Clean/Features/`) live in `Data/Clean/`, while **`34` verified empirical and reference CSVs** sit in `Data/Merged/` (passing `8/8` checks in `Final_Merged_Data_Verification.csv`):

* **Conflict, Protest & Qualitative Evidence (`Data/Merged/`):**
  * `SCAD_Master_Events_OPs.csv` (`531` unique SA events `2000–2017`; `13` screened education candidates; `17` discrepancy checks logged in `SCAD_Events_OPs_Discrepancy_Register.csv`), plus source/dictionary audit tables.
  * `#FeesMustFall` Inquiry (`2015–2017`): `FMF_Protest_Timeline_2015_2016.csv` (`14`), `FMF_Financial_Policy_Consequences_2015_2017.csv` (`19`), `FMF_Student_Grievances_Demands_2015_2016.csv` (`14`).
  * Contemporary & Institutional Evidence: `Text_Prov_Incident_Evidence.csv` (`6` coded cases `2015–2026`), `EWN_CPUT_Incident_Evidence.csv` (`2026`), `SANews_Institutional_Damage_Evidence.csv` (`23`), `SANews_Qualitative_Evidence.csv` (`10`), `University_Labour_Disputes_2024.csv` (`4` CWAO disputes).
* **Enrolment, Institutional Footprints & NSFAS Context (`Data/Merged/`):**
  * `University_Institutional_Context.csv` (`25` universities: 2014 headcount + Q1021 2005–2014 damage + ZAR/student), `University_Campus_Reference.csv` (`120` verified campuses across `26` universities), `University_First_Time_Undergraduates.csv` (`150` institution-year records `2009–2014`).
  * `TVET_Institutional_Context.csv` (`50` TVET colleges: 2014 enrolment `702,383` + Q1021 1994–2014 damage `R9.33M`, preserving `Tshwane North` as `NaN`), `TVET_College_Enrolment_2014.csv`, `NSFAS_Loans_Bursaries_2011_2014.csv` (`4` yrs: `R5.68bn` $\rightarrow$ `R8.96bn`).
* **Damage Registries & Sasria Special-Risk Insurance (`Data/Merged/`):**
  * `University_Annual_Damage_2005_2014.csv`, `TVET_Annual_Damage_2000_2014.csv`, `University_Vandalism_Repair_Costs.csv` (`2020–2021`, `R32.79M`), `Reported_Damage_Estimates_Registry.csv` (`12` cross-source comparisons).
  * `SASRIA_Event_Loss_History.csv` (`25` major events `1994–2025`), `SASRIA_Higher_Education_Claims.csv` (`3` student-protest waves = `R779.6M`, `42.4%` of non-CAT losses), `SASRIA_Annual_Loss_Ratios.csv` (`2013–2026`), `SASRIA_Source_Information.csv`, and `escalation_ladder_reference_and_mapping_2000_2026.csv`.
* **Quarantined Prototype Sandbox (`Data/Clean/` only, excluded from `Data/Merged/`):**
  * `university_operations_clean.csv`, `student_grievances_clean.csv`, `protest_incidents_clean.csv`, and `sasria_claims_clean.csv` (`data_dictionary_clean.csv`) are explicitly marked *synthetic simulation data* and reserved solely—after leakage-safe cleaning into `Data/Clean/Features/`—for pipeline and UI stress testing until Northern Cape pilot records arrive.
