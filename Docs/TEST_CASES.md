# Student-Voice — Feature Test Cases & QA Verification Guide

**Platform:** Student-Voice (`App/app.py`, `App/engine.py`)  
**Live Deployment:** [https://studentvoice.streamlit.app/](https://studentvoice.streamlit.app/)  
**Local Run Command:** `streamlit run App/app.py` (from repository root)  
**Default Pilot Scope:** Northern Cape (`Sol Plaatje University`, `Northern Cape Urban TVET College`, `Northern Cape Rural TVET College`, `University of South Africa — Kimberley Regional Service Centre`)

---

## Pre-Test Setup Checklist

1. Confirm dependencies are installed: `pip install -r requirements.txt` (for local testing).
2. Confirm clean Northern Cape baseline data files exist under `App/data/` (auto-generated on first app load if absent):
   * `App/data/pilot_tickets.json` (`6` Northern Cape pilot cases)
   * `App/data/signed_up_institutions.json` (`6` Northern Cape pilot sites)
   * `App/data/platform_reviews.json` & `App/data/platform_reviews.csv` (`3` baseline reviews)
3. *(Optional for live background email tests)* On Streamlit Cloud (**Settings → Secrets**) or `.streamlit/secrets.toml` locally, configure:
   ```toml
   SMTP_PASSWORD = "your-16-char-gmail-app-password"
   SMTP_SENDER = "siyajndzobs@gmail.com"
   ```

---

## Suite 1 — Public Landing Page (`Overview`)

| ID | Feature / Check | Steps to Execute | Expected Result |
| :--- | :--- | :--- | :--- |
| **TC-1.1** | Top Header & Responsive Full-Width Layout | Open [studentvoice.streamlit.app](https://studentvoice.streamlit.app/) (or local `Overview`). | Top bar (`SV Student Voice`, `★ Platform Reviews`, `Public View - No Login Required - Live`, `Admin Login`) is completely visible below Streamlit Cloud's top toolbar with crisp text contrast and minimal side-margin waste. |
| **TC-1.2** | Portal Entry Strip & Navigation Cues | Inspect the 3 cards under `SELECT YOUR PORTAL TO ENTER THE PLATFORM`. | Displays **Enter Student Portal**, **Enter SRC / Handler Queue**, and **Enter Management Dashboard** cleanly side-by-side. |
| **TC-1.3** | Chart 1 — National Infrastructure Damage (`2000–2026`) | Inspect Chart 1 & hover over points. | Plots `2000–2026` national figures (`2013: R4.1M`, `2015/16: R300.3M`, `FMF 2015–18: R786.0M`, `2020–21: R32.8M`, `2025 Fort Hare: R250M–R500M`); leader arrows keep all text clear of the curve. |
| **TC-1.4** | KPI Cards & Charts 2–3 (`Protest Dynamics`) | Inspect right KPI column, Chart 2 (`SCAD` seasonality), and Chart 3 (`Root Grievance Drivers`). | KPI cards show `42.4%`, `57.1%`, and `0.766 ROC-AUC`. Chart 2 shows shaded `Registration (38.5%)` and `Pre-Exam / Fees (46.2%)` bands at the top with no overlap; Chart 3 ranks grievance counts (`n=21`). |
| **TC-1.5** | Bottom Sasria Card & Official Link | Scroll to `Sasria Resilience Context` card at bottom. | Blue button `Visit Official Sasria Site: www.sasria.co.za ↗` stays cleanly inside the card border and opens Sasria in a new browser tab. Notice there is **no** duplicate Sasria button in the top header. |

---

## Suite 2 — Student Portal (`Submission Receipt`, `Cognitive Flow` & `Northern Cape Tracker`)

Navigate via **Access Student Portal →**.

| ID | Feature / Check | Steps to Execute | Expected Result |
| :--- | :--- | :--- | :--- |
| **TC-2.1** | Strictly Northern Cape Pilot Badge & Dropdown | Check pilot badge and open **Select Campus / TVET College**. | Badge states `Northern Cape Pilot Active`. Dropdown lists **only** the `6` Northern Cape sites (`SPU North/Central/South`, `NC Urban TVET`, `NC Rural TVET`, `UNISA Kimberley`). |
| **TC-2.2** | Experiential Quick-Fill & Live Triage Preview | Click **NSFAS Allowance Delay** quick-example button; toggle **Collective Petition** (`30` signatures). | Description field auto-fills; right-hand **Live Automated Triage Preview** immediately updates Suggested Category (`Funding`), Model Confidence `%` + bar, External Agency (`NSFAS`), Priority Score/Tier, Assigned SRC Contact (`SRC Financial Aid & Bursaries Officer`), Assigned School Management (`Deputy Director: Bursaries & Financial Aid`), and SLA target (`3 working days`). |
| **TC-2.3** | Validation Guard on Empty Submit | Clear the description box and click **Submit to Student-Voice Ledger**. | Shows clear red error banner asking for a description; no blank ticket is created. |
| **TC-2.4** | Persistent Interactive Submission Receipt | Refill via **Res Geyser / Water Fault** (or custom text), pick a Northern Cape campus, and click **Submit to Student-Voice Ledger**. | Green **Submission Confirmed** card remains visible after rerun showing: **Ticket Number** (`SV-2026-01xx`), **Response SLA Window & Target Deadline Date**, **Assigned SRC Contact**, **Assigned School Management** (Office + Deputy + Escalation Sponsor), 4-step progress bar, `.txt` **Download Official Confirmation Receipt**, and auto-selects the new ticket in the inspector below. |
| **TC-2.5** | Strictly Northern Cape Tracker & Filters | Inspect **Live Grievance & Petition Status Tracker**; test **Filter by Institution** and **Filter by Status**. | **Zero** out-of-province institutions (no Fort Hare, no CPUT) appear. Columns show `ticket_id`, `institution_name`, `campus_name`, `province` (`Northern Cape`), `assigned_src_officer`, `assigned_deputy`, `sla_days`, `days_open`, and `status`. Filters update rows cleanly. |
| **TC-2.6** | Interactive Tracker Actions (`+1 Co-Sign`, `Flag`, `Resolve`) | Select any ticket in **Interactive Ticket Ownership, SLA & Feedback Inspector** and click **+1 Co-Sign / Support Issue**, **Flag Category for Human Review**, and **Confirm Issue Resolved**. | Each click persists across rerun, increments counts or updates flags/status cleanly, and displays a persistent green confirmation banner (`last_student_action`). |

---

## Suite 3 — SRC & Handler Queue

Navigate via **Access Queue →**.

| ID | Feature / Check | Steps to Execute | Expected Result |
| :--- | :--- | :--- | :--- |
| **TC-3.1** | Scoped KPIs & External Agency Filter | Inspect the 4 top KPIs and toggle options in **Filter by External Agency Dependency** (`NSFAS`, `DHET`, `Municipality`, `None`). | All rows belong to Northern Cape Pilot campuses (`SV-2026-0101` .. `0106` + new submissions); table includes `assigned_src_officer`, `assigned_deputy`, and `sla_days`. |
| **TC-3.2** | Handler Confirmation & Audit Persistence | Choose a ticket under **Handler Confirmation & Retraining Feedback**, update Category or Status, enter a de-identified note, and click **Confirm Review & Log to Monitoring**. | Persistent green confirmation banner names the Ticket ID, new Category/Status, SRC Officer, and School Management Owner; entry appears inside **View Logged Handler Corrections** (`Monitoring/handler_corrections_log.csv`) and updates `Monitoring/drift_audit_log.json`. |

---

## Suite 4 — Management Dashboard & Core Sasria Hub

Navigate via **Access Dashboard →**.

| ID | Feature / Check | Steps to Execute | Expected Result |
| :--- | :--- | :--- | :--- |
| **TC-4.1** | Northern Cape Campus Scorecard | Check the **Campus Early-Warning Scorecard (6 Drivers)** tab. | Table lists **exactly 6** Northern Cape sites (`CAM_026`, `CAM_040`, `CAM_049`, `CAM_092`, `TVET_031`, `TVET_032`), all displaying `province = Northern Cape`, plus `score_0_100`, `risk_tier`, and caution flags. |
| **TC-4.2** | Live Stress Simulator & Reversible Reset | Adjust any driver sliders (e.g., set Funding Delay Rate to `0.18`, Grievances/1k to `15.0`) and click **Apply Live Simulation to Campus Scorecard**; then click **Reset Simulation**. | Applying simulation shows confirmation banner and raises the selected campus's score/tier + bar chart breakdown; **Reset Simulation** restores the baseline scorecard and confirms reset. |
| **TC-4.3** | Core Sasria Resilience Hub (Privacy Firewall) | Switch to **Core Sasria Resilience Hub (Isolated)** tab. | Blue POPIA Firewall banner confirms zero student grievance records reach this hub; displays Top 10 Non-CAT Sasria Major Losses chart, Annual Loss Ratio line chart (`2013–2026`), coverage benchmarks, and working official Sasria link button. |

---

## Suite 5 — Learn Hub & Platform Reviews (`★ Platform Reviews`)

Navigate via top header **★ Platform Reviews** (or **← Back to National Overview** to return).

| ID | Feature / Check | Steps to Execute | Expected Result |
| :--- | :--- | :--- | :--- |
| **TC-5.1** | Education Tables & Empirical Cost Charts | Inspect routing table, Escalation Ladder table, `#FeesMustFall` bar chart, and `2020–2021` vandalism repair chart. | Routing table lists Category, School Management Office, Assigned SRC Officer, External Body, and SLA Days matching Student Portal. |
| **TC-5.2** | Empty Review Validation | Leave feedback comment empty and click **Submit Platform Review**. | Displays red error prompt asking for a comment; nothing saved. |
| **TC-5.3** | Submit Review, CSV/JSON Storage & Email Dispatch | Select Institution, enter Role, Rating (`1–5`), Usability option, and Comment; click **Submit Platform Review**. | 1. Average rating & review count update cleanly.<br>2. Review appends permanently to `App/data/platform_reviews.json` and `App/data/platform_reviews.csv`.<br>3. Clicking **Download Recorded Reviews Dataset (.csv)** downloads all rows cleanly.<br>4. Confirmation banner reports email status to `siyajndzobs@gmail.com` (**Sent** immediately if `SMTP_PASSWORD` secret is set, or **Queued** alongside a pre-filled **Send Review Email Directly to `siyajndzobs@gmail.com` ↗** button). |

---

## Suite 6 — Admin Login & Provincial Scaling Console (`Admin Login`)

Navigate via top-right **Admin Login** button.

| ID | Feature / Check | Steps to Execute | Expected Result |
| :--- | :--- | :--- | :--- |
| **TC-6.1** | Invalid Credential Rejection | Try username `Des` with password `wrongpass` (or unknown user with `OptiMinds2026`) and submit. | Displays red error message (`Invalid username or password...`) without crashing. |
| **TC-6.2** | Valid Login (All 4 Admin Handles) | Sign in sequentially (using **Sign Out** between checks) with `Des`, `Siya`, `Hlogi`, and `Sima` using password `OptiMinds2026`. | All `4` usernames authenticate cleanly, display full member name in header session bar, and change top button to `● Admin (<username>)`. |
| **TC-6.3** | Existing Signed-Up Institutions Registry | Inspect **Existing Signed-Up Institutions (6)** tab immediately after login. | Displays `6` signed-up sites (`Active Provinces: 1 — Northern Cape`) backed by `App/data/signed_up_institutions.json`. |
| **TC-6.4** | Option A — Scale from Verified 170-Site Registry | Go to **Add New Province / Institutions for Scaling** → pick a province (e.g., `Western Cape` or `Gauteng`), select 1+ campuses, and click **Onboard Selected Institutions**. | Persistent confirmation banner updates count (`6 → 7+`); newly onboarded site appears in **Existing Signed-Up Institutions** and unlocks under the sidebar's `All Signed-Up Pilot & Scaled Institutions` option. |
| **TC-6.5** | Option B — Register Custom Province / Institution | Under **Option B**, pick a province (e.g., `Mpumalanga`), enter `University of Mpumalanga` + `Mbombela Main Campus`, choose sector/students, and click **Register & Scale New Institution**. | Assigns auto-ID (`SCALED_001`), persists to `signed_up_institutions.json`, shows confirmation banner, and makes the custom site selectable across portals when Scaled scope is active. |
| **TC-6.6** | Offboard Scaled Site (With Pilot Protection) | Return to **Existing Signed-Up Institutions** → select a newly added `SCALED_001` site under **Offboard a Scaled Institution** and click **Remove Scaled Site**. | Removes the scaled test site cleanly; core Northern Cape Pilot sites (`is_core_pilot: true`) cannot be accidentally deleted from the offboard list. |

---

## Suite 7 — Breadcrumb Navigation & Automated Regression Command

1. **Breadcrumb Check:** On any sub-page (`Student Portal`, `SRC Queue`, `Management Dashboard`, `Learn Hub`, `Admin Console`), click **← Back to National Overview** to confirm clean return to `Overview`.
2. **Automated Regression Check (Run Before Any Git Push):**
   ```powershell
   python -m py_compile App/app.py App/engine.py Monitoring/monitoring_utils.py
   streamlit run App/app.py --server.headless true
   ```
   *(Recommended if you run `AppTest` via Anaconda Python: execute the headless `streamlit.testing.v1.AppTest` navigation check to confirm `0` uncaught exceptions across all 6 views before pushing to GitHub.)*
