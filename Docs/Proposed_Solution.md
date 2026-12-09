# Proposed Solution

**DIRISA Student Datathon Challenge 2026**  
**Team OptiMinds | Sol Plaatje University**  
*Opted Challenge Pillars: Early Intervention and Education (with Core Sasria Collaboration)*

---

## Proposed Solution in a Nutshell

Rooted in the *DIRISA Student Datathon Challenge 2026 Brief* [13], **Student Voice** is a data-informed grievance-to-resolution, early-warning, and education platform built for South African public universities and TVET colleges. Rather than relying on fragmented letters, emails, and ad-hoc meetings, our end-to-end pipeline transforms multi-source historical protest, enrolment, financial, and Sasria insurance data (`34` verified datasets across `170` higher-education sites) into actionable features, calibrated models, and role-based dashboards inside one unified web application.

The system connects **data $\rightarrow$ feature engineering $\rightarrow$ models $\rightarrow$ dashboards** in a closed operational loop:
1. **Unified Grievance Ticketing & Six-Stage Escalation Tracking:** Every student query or collective petition receives a tracking ID, assigned handler and deputy, response deadline, external-agency tag (`NSFAS`, `DHET`, `Municipality`), and live status on Student, SRC, and Management dashboards.
2. **Query-Level Triage Model (Inside Ticketing):** Categorizes incoming queries across seven verified grievance domains (`Funding`, `Student Debt`, `Accommodation`, `Food Support`, `Academic Access`, `Campus Services`, `Communication`) and ranks urgency using a **TF-IDF + Logistic Regression and Domain-Lexicon Hybrid** (`61.3%` Macro-F1 on real historical texts), automatically flagging low-confidence queries (`confidence < 0.65`) and >7-day unanswered tickets for human review.
3. **Institution-Level Early-Warning Indicator (Management Dashboard):** Computes a transparent **6-Driver Weighted Risk Scorecard (`0–100` $\rightarrow$ `Low <35`, `Medium 35–64`, `High >=65`)** alongside an **L2 Logistic Regression** companion (`ROC-AUC 0.766–0.769`, `PR-AUC 0.461–0.470` on out-of-time `2023–2026` testing vs. `0.572` for static historical priors). The `High` tier concentrates `48.5%` damage risk inside just `16.7%` of campus-months (`Medium + High` captures `84.8%` of property-damage events), highlighting where frustration is building up *before* property destruction occurs.
4. **Learn Hub (Education Pillar) & Core Sasria Resilience Hub (Stakeholder Pillar):** The **Learn Hub** educates students on grievance channels, expected timelines, lawful peaceful protest rights, and verified financial/academic consequences of vandalism. Because our empirical audit showed that higher-education protests account for **42.4% (`R779.6 million`) of all non-catastrophic major losses** in Sasria's 1994–2025 loss history, the **Sasria Resilience Hub** is integrated as a **core pillar** of the platform—enabling institutions to monitor insured asset coverage ratios, loss history, and broker/claim readiness while enforcing a strict privacy firewall that never exposes student or grievance data to Sasria, brokers, or campus security.

### Why the Northern Cape
* **Home-province access & dual-sector pilot:** Sol Plaatje University is in Kimberley, alongside `UNISA Kimberley` (`4` university sites) and `Northern Cape Urban` and `Northern Cape Rural` TVET colleges (`13,880` combined 2014 TVET students), allowing direct first-hand engagement with students, SRCs, staff, and management.
* **Empirical blind-spot proof:** Both Northern Cape TVET colleges recorded `R0` cumulative damage in 1994–2014 parliamentary returns, yet in June 2025 offices at Northern Cape Urban TVET College were set alight following delayed NSFAS disbursements [5]. Historical `R0` or unreported baselines do not immunize campuses against external funding shocks.
* **Scalable national template:** The architecture covers all `120` verified campuses across `26` public universities and all `50` public TVET colleges, enabling national rollout after the Northern Cape pilot.

---

## 1. Problem Statement

South African higher education institutions face recurring, costly protest escalation. DHET reported roughly `R300 million` (`R300.30 million` across `14` quantified universities) during the 2015/16 `#FeesMustFall` wave [1], rising to over `R786 million` in direct university damage across 2015/16–2017/18 [2], while the Presidential Commission documented `R2.33 billion` for the 2016 zero-percent fee freeze and `R16.20 billion` in reprioritized MTEF funding. Property destruction remains acute: in 2020–2021 ministerial repair costs totaled `R32.79 million` (`83.5%` at UKZN alone); in 2025, Fort Hare damage was estimated at `R250m–R500m` by Parliament [3], `R300m` by Daily Maverick [4], and `R409.6m` in Sasria claims; and in June 2025 Northern Cape Urban TVET offices were torched over NSFAS delays [5].

Across Stellenbosch [8] and Rhodes [9, 16], students and SRCs cited poor urgency and unacknowledged memoranda, while administrators lacked shared tracking records. Compounding this campus communication gap in **2026**, the National Student Financial Aid Scheme (`NSFAS`) owes South African public universities over **`R9.5 billion`** in outstanding tuition fees for the 2026 academic year while confronting an overall budget shortfall exceeding **`R20 billion`** without National Treasury emergency bailouts—forcing delayed final payments to tertiary institutions. In our coded empirical audit, **`0/6` (`0%`)** of public reports capture response times or prior memorandum status—meaning risk becomes publicly visible only *after* Stage 5–6 escalation. Furthermore, `42.4%` (`R779.6m`) of Sasria's non-catastrophic major losses stem from three university protest waves (`2015`, `2016`, `2025`), demonstrating why students, SRCs, universities, and Sasria [11, 12] require a collaborative **Early Intervention** and **Education** system that separates external NSFAS payment bottlenecks from internal campus administration without restricting lawful, peaceful protest [13].

---

## 2. Proposed Solution

### Evidence-Informed Data Pipeline 
We constructed a `34`-dataset empirical corpus strictly scoped to South Africa (`2000–2026`), integrating:
* **Conflict & Escalation:** SCAD national events (`531` events `2000–2017`; `13` screened education candidates), the `#FeesMustFall` timeline and formal student demands, 2024 university labour disputes (`CWAO`), coded public incident evidence (`n=6`), `SAnews` (`n=33`), and `EWN` (`CPUT 2026`).
* **Enrolment & Normalization:** DHET university institutional context (`25` universities), campus reference (`120` campuses across `26` universities), first-time undergraduates (`2009–2014`), TVET institutional context (`50` colleges; `702,383` students), and NSFAS loans and bursaries `2011–2014` (`R5.68bn` $\rightarrow$ `R8.96bn`).
* **Damage & Sasria Insurance:** Parliamentary Q1021 university (`2005–2014`) and TVET (`1994–2014`, `R9.33m`) damage records, 2020–2021 repair costs (`R32.79m`), a registry of reported damage estimates, and Sasria PMG May 2026 claim histories and loss ratios (`1994–2026`).

Our EDA established three empirical rules built directly into our features: (1) normalize losses and ticket pressure per enrolled student (e.g., Fort Hare reached `R91.86/student` in 2005–2014 vs. `R28.53` at UFS; Ehlanzeni reached `R282.3/student` among TVETs); (2) treat the `48%` of universities with no reported damage and `R0` baselines cautiously via explicit missingness flags rather than assuming immunity; and (3) separate external dependencies (`NSFAS`/`DHET`), which drive `57.1%` of coded fee/funding grievances and carry acute 2026 systemic exposure as NSFAS owes public universities over `R9.5 billion` in 2026 tuition fees amid an overall `>R20 billion` shortfall.

### Unified Ticketing Workflow & Six-Stage Escalation Ladder
Student Voice overlays existing institutional governance without replacing campus rules. Students submit private queries or group petitions (reaching institutional signature thresholds) into one shared online ledger. Every case is tracked with a case number, assigned handler and deputy, SLA countdown, external-agency tag (`NSFAS`, `DHET`, `Municipality`), and placement on our six-stage escalation ladder mapped to the OECD/EU-VRi unrest framework:
`1. Individual query` $\rightarrow$ `2. Unresolved or repeated` $\rightarrow$ `3. Memorandum with signatures` $\rightarrow$ `4. Public ultimatum/statement` $\rightarrow$ `5. Organised action` $\rightarrow$ `6. Property damage`. Missed deadlines auto-escalate up the institutional hierarchy [15].

### How Data Informs Our Two Models & Application Functionality
All predictive features enforce a strict zero-leakage intake/temporal contract, summarized in two production models:

**1. Query-Level Triage Model (Inside Ticketing)**
* *Inputs & Features:* Cleaned intake query text, `7` domain keyword lexicons, external-agency hint (`NSFAS`/`DHET`), deterministic urgency-tone score, collective petition flag, log-scaled number of students affected, prior repeat count (`Stage 2`), and calendar window—with zero post-outcome leakage.
* *Method & Verified Results:* Combines **TF-IDF + Logistic Regression** with a **Domain-Lexicon Fallback** when top-class confidence `< 0.65` plus deterministic SLA rules (`>7 days` unanswered raises queue priority). After template-disjoint `GroupKFold` validation, zero-shot testing on `39` real historical/commission texts achieved `62.4%` Macro-F1 (`Rule-Lexicon`) and `61.3%` (`Hybrid`), flagging `46.2%` of out-of-domain inputs for handler verification. The model orders handler queues—never campus security—and will be retrained on student-written Northern Cape survey and pilot tickets.

**2. Institution-Level Early-Warning Indicator (Management Dashboard)**
* *Inputs & Features:* `29` size-normalized campus-month ratios (funding delay rate, financial exclusion rate, service complaint rate, accommodation pressure ratio, grievances per 1,000 students, unresolved ticket rate), missingness-safe delay flags (`8%` missing durations), causal 3-month protest momentum, and Laplace-smoothed academic-calendar weights (`Feb=2.40×`, `Sep/Oct=1.92×`, capturing `38.5%` Feb–Mar and `46.2%` Sep–Oct SCAD education clustering).
* *Method & Verified Results:* Evaluated on an out-of-time split (`Train 2011–2020`, `Val 2021–2022`, `Test 2023–2026`, `n=4,431` campus-months), the **6-Driver Weighted Risk Scorecard (`0–100`)** achieves **`0.766` ROC-AUC (`0.461` PR-AUC, `0.129` Brier)**—matching **L2 Logistic Regression (`0.769` ROC-AUC)** and **HistGradientBoosting (`0.767` ROC-AUC)** while vastly outperforming **Static Historical Priors (`0.572` ROC-AUC)**. Its `High (>=65)` tier identifies `48.5%` next-month damage risk inside `16.7%` of campus-months (`Medium + High` captures `84.8%` of damage events) with consistent equity across university types (`0.741–0.795` AUC) and campus settings (`0.746–0.795` AUC).

### Integrated Application Dashboards & Core Sasria Resilience Hub
The Streamlit web application serves four connected stakeholder workspaces from one pipeline:
* **Student Portal:** Log private queries or sign collective petitions, inspect auto-routed department/external-agency ownership, view live SLA progress, and contest AI classifications.
* **SRC Tracker:** Monitor aggregate unresolved backlogs, overdue memoranda (`Stage 2–3`), and campus escalation-ladder status alongside management responses.
* **Management Early-Warning Dashboard:** View campus-level `Low / Medium / High` Escalation Pressure badges (`0–100` Scorecard), exact driver contributions (`NSFAS delays`, `exclusions`, `backlog`), and external-agency bottlenecks for proactive intervention.
* **Learn Hub & Core Sasria Resilience Hub:** The **Learn Hub** explains grievance routing, timelines, peaceful protest protections, and verified damage consequences (`R786m` FMF damage, `R16.2bn` fiscal trade-offs). As a **core stakeholder pillar**, the institution-only **Sasria Resilience Hub** links risk offices to Sasria cover guidance (`1994–2026` loss-ratio context, insured asset coverage ratio, and broker contacts) while guaranteeing via strict access isolation that grievance records never reach Sasria, insurers, or security.

---

## Mandate, Constitutional Stance & Insurance Contingency

* **We are NOT here to stop or suppress strikes:** Protesting is a protected constitutional right in South Africa. Student-Voice never surveils activists, scores protest participation as misconduct, or feeds complaints to campus security.
* **Opening a Window of Transparent Accountability:** Campus disruptions frequently escalate when **university staff, management, or SRCs delay responses** until frustration boils over. Student-Voice opens a structured **early-intervention window** before Stage 6 destruction—attaching clear ticket numbers, SLA deadlines (`2–4 working days`), named SRC/Management owners, and automated `>=7-day` overdue flags so delays are visible and accountable.
* **Contingency via Insurance Through Sasria:** In case protests still occur and result in infrastructure or property destruction, Student-Voice embeds the **Core Sasria Resilience Hub** directly into institutional governance so universities and TVET colleges monitor asset cover ratios, special-risk exposure (`42.4%` of Sasria's non-CAT major losses), and claims readiness under strict POPIA isolation from student records.

---

## 3. Policy & Accountability Framework for All Concerned Parties

| Concerned Party | Governing Policy, Rights & Accountability Rules |
| :--- | :--- |
| **Students & Collective Petitioners** | Protected right to peaceful, lawful protest; private query or collective petition intake (`Stage 1–3`) without intimidation; receives immediate ticket confirmation with response duration, named SRC & Management owners, and the right to contest automated triage classifications. |
| **Student Representative Council (SRC)** | Co-stewards open petitions and overdue `>=7-day` items with shared visibility alongside Management; prohibited from silently stalling or gatekeeping grievances; reviews flagged classifications (`conf < 0.65`). |
| **University & TVET Staff / Management** | Bound by transparent SLA turnaround windows (`2–4 working days` per category) and executive escalation when tickets go overdue; uses the `6-Driver Early-Warning Scorecard` strictly for proactive administrative support (`Medium/High` triggers 48h joint desk action), never punitive suppression. |
| **External Agencies (`NSFAS`, `DHET`, Municipalities)** | Explicitly tagged (`external_agency_hint`) on all funding, tuition-arrears, and utility bottlenecks (e.g., `2026` NSFAS `>R9.5B` tuition arrears / `>R20B` shortfall) so systemic delays trigger joint external-agency escalation rather than being hidden behind campus-staff blame. |
| **Sasria & Institutional Risk Offices** | Operates strictly behind an **Institution-Only Privacy Firewall**: **zero student names, grievance texts, or petition lists** ever reach Sasria, brokers, or insurers. Provides proactive contingency assurance and post-incident property recovery readiness if unrest damages campus infrastructure. |
| **Data, POPIA & AI Oversight** | Minimal de-identified storage; strict separation of quarantined synthetic sandbox data from empirical records (`Data/Merged/`); handler corrections logged in `Monitoring/` before scheduled retraining; humans retain final authority over every ticket and alert. |

---

## 4. Pilot and Rollout

We propose a three-year Northern Cape pilot across Sol Plaatje University (`3` campuses), `UNISA Kimberley`, and `Northern Cape Urban` and `Northern Cape Rural` TVET colleges:
* **Year 1 (Onboarding & Calibration):** Load campus hierarchies, standard query categories, signature thresholds, and SLAs with Student Affairs and SRCs; collect Northern Cape student/staff/SRC Microsoft Forms responses to calibrate `Query-Level` NLP weights and Northern Cape regional thresholds (`0.676` baseline AUC in provincial subgroup audit).
* **Year 2 (Live Operation & Quarterly Review):** Full multi-campus operation with quarterly SLA audits, human-correction retraining on held-out cases, and joint NSFAS/DHET escalation reporting.
* **Year 3 (Evaluation & National Rollout):** Evaluate median resolution duration, `%` resolved within SLA, student awareness/trust surveys, and readiness across all `26` universities and `50` TVET colleges. Protest frequency is tracked neutrally as context—never as a punitive target.

---

## 5. Data and Understanding of the Submission

While the challenge starter context emphasized 2015–2017, our `2000–2026` empirical audit (`38` raw files, `40` cleaned files, `34` merged analytical datasets) revealed three critical data realities that shaped our final design:
1. **Era-segmented historical continuity:** `SCAD` (`531` national events, `13` education candidates) terminates in `2017`, leaving a `2018–2024` longitudinal gap bridged by targeted snapshots (`2020–2021` vandalism repairs, `2024` labour disputes, `2013–2026` Sasria ratios) and coded cases (`n=6`). Consequently, historical public data calibrates seasonality, normalization, and domain priors rather than training a black-box protest predictor directly.
2. **Simulated data kept separate:** Simulated data was used only to stress-test the models and application until real Northern Cape pilot records arrive, and was never mixed into the evidence base.
3. **Privacy, POPIA & Human Oversight:** Personal identifiers are stripped prior to analysis, missing values and conflicting cross-source estimates are preserved with provenance rather than imputed, handler corrections are logged before scheduled retraining, and humans retain final authority over every ticket priority and escalation alert.

---

## References

[1] SAnews, “R300m cost of damage at universities,” *South African Government News Agency*, Apr. 12, 2016.  
[2] “Destructive Fees Must Fall protests cost universities R786m,” *Business Day*, Aug. 8, 2018.  
[3] Parliament of South Africa, “Media statement: Higher Education Committee resolves to conduct urgent oversight visit to University of Fort Hare,” Oct. 18, 2025.  
[4] “MPs slam Fort Hare management over collapsing governance in wake of violent student protests,” *Daily Maverick*, Oct. 22, 2025.  
[5] S. Kwon Hoo, “Protesters torch Northern Cape TVET College offices,” *Diamond Fields Advertiser*, Jun. 4, 2025.  
[6] “Parly's higher education committee chair says University of Fort Hare protests could have been avoided,” *EWN*, Oct. 27, 2025.  
[7] “Is South African higher education going up in flames?” *Times Higher Education*.  
[8] “It's quietly bustling at Stellenbosch University, despite students raising a number of grievances,” *Daily Maverick*, Mar. 16, 2021.  
[9] “Rhodes University students protest over fees protocol,” *SABC News*.  
[10] I. Nkadimeng, “Universities and TVETs owe NSFAS R11.94bn, says Nkabane,” *TimesLIVE*, Jun. 9, 2025.  
[11] Sasria SOC Limited, “Corporate Plan 2024/25” and PMG Select Committee Presentation, May 2026.  
[12] Sasria, “Cover for tertiary institutions.” Available: https://sasria.co.za/our-offerings/tertiary-institutions/  
[13] DIRISA, “DIRISA Student Datathon Challenge 2026: Student Challenge Brief,” CSIR, Pretoria, 2026.  
[14] University of the Free State, “2025 SASSE National Report launched,” Oct. 9, 2025.  
[15] Press Information Bureau, Government of India, “Launch of Grievance Redressal Portal of UGC,” Mar. 23, 2015.  
[16] “Rhodes students barricade campus over fee payment dispute,” *Daily Dispatch*, Sep. 30, 2026.
