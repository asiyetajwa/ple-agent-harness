### Deliverables Completed

1. **Formal Engineering Memorandum (`/filesystem/Corwyn_PTO_Memo.docx`)**
   - Addressed to **Lena Kovalchuk** (SOC Shift Supervisor, System Operations Center) from the **DER Program Office**, dated **07/14/2025**, prepared for signature by the Office's **Reviewing Engineer, P.E.** (7 pages, visually verified via PDF/PNG rendering).
2. **OpenProject Work Package (`#47`)**
   - Created one new Task work package in **DER Program Backlog Review** (`project_id=3`, `identifier='der-backlog-review'`): **`PXA-2023-0629 — Corwyn Office Complex PV: PTO Hold & Pre-PTO Settlement`** (Priority: High; Assignee: S. Rennick; Watchers: Lena Kovalchuk, Marcus Deele, Sam Petrakis; Dates: `2025-07-14` to `2025-08-04`), recording the PTO determination and every pre-PTO settlement item and responsible party, including a consolidated checklist for **Corwyn Realty Partners**.

---

### Determination (Record as of 07/14/2025)

**HOLD — Permission to Operate (PTO) CANNOT issue on 08/04/2025 on the current record.**  
Under **APUC Tariff Vol. III §12.6**, **TCS-02 Rev 1 §5**, **DIS-01 Rev 4 §6**, **ISA §6.1–§6.2**, and **Program Directive DIR-2025-0627**, no interim, conditional, or provisional PTO is permitted.

---

### Items Standing in the Way of PTO (Within Scope)

1. **Item 1 (Primary Technical & Compliance Blocker) — Utility RTU Station AC Power Architecture & Loss of Live Telemetry While POI Recloser Is Open**
   - **What it is & what it rests on:** Drawing `E-101 Rev C` supplies the customer-provided dedicated 20 A, 120 V station AC circuit (`PP-1` Circuit 1) feeding the utility RTU enclosure and its 1.5 kVA online UPS (`5.5 h` runtime) via `TX-1` (15 kVA) from a 40 A breaker in `SWBD-PV`—electrically **downstream** of the utility POI recloser, `PSW-1`, `T-1`, and `SWBD-PV` 1,200 A main breaker. Per `WT-0629-01`, the POI recloser opened at `15:35` on `07/08/2025` under switching order `DO-2025-0677` and must remain open before PTO (`ISA §6.1`). `PP-1` lost power at `15:35` on `07/08/2025`, depleting the UPS at approximately `21:05` on `07/08/2025` (`144 h` open by `07/14/2025`). SOC's `07/08/2025` live-telemetry confirmation on `CX-CW-01 Rev 2` was taken only during that temporary closure and does not satisfy **TCS-02 §5(c)** (valid live telemetry *"at the moment PTO is issued"*), **ISA §6.2**, **DIS-01 §6**, or **Tariff §12.6**. This topology also prevents SCADA supervision of initial parallel operation (**ISA §6.3**, **DPS-07 §6.3**, **§4.2(4)**) and causes RTU shutdown during any post-PTO disconnection, clearance, or outage exceeding `5.5 h` (**ISA §8.3, §8.5, §8.6**), breaching **TCS-02 §3.4** and **§4.3** (≥99.5% availability). Customer-owned station AC service (**ISA §5.2**, `WEP-25-0317`) and live telemetry readiness (**TCS-02 §5**) are not excluded by Matter 1.
   - **What must be done & by whom:**
     - **Corwyn Realty Partners (Nadia Ferreira-Holt) & Brantley Electric Company (K. Osei, Lic. #EC-12306):** Re-feed the dedicated 20 A, 120 V RTU station AC branch circuit from a continuously energized, utility-independent source—fastest path is a new dedicated 20 A breaker in existing office building panel `LP-2` (ground-floor parking-structure electrical room per `E-401 Rev C`, kept independent of `DAS-1` circuit 14 and `SWBD-PV`)—or an approved utility-side source; permanently disconnect `PP-1` Circuit 1 from the RTU feed; issue `E-101 Rev D`.
     - **Alleniom DER Program Office — Contracts:** Issue written design-change consent under **ISA §8.7** and **§12.1–§12.2** (capacity and POI are unchanged, so **DIS-01 §7** withdrawal/reapplication is not triggered).
     - **City of Wrenford Department of Inspections — AHJ (Dolores Achebe):** Issue permit amendment under `WEP-25-0317`, inspect the reworked circuit under NFPA 70 (2023), and issue supplemental Certificate of Final Approval (**ISA §6.2**).
     - **Alleniom SCADA/EMS Engineering (Marcus Deele):** Review/accept `E-101 Rev D`, coordinate physical landing inside the locked RTU enclosure (**TCS-02 §7.6**), verify UPS battery recovery/health, and verify valid SCADA points with the POI recloser **OPEN**.
     - **Alleniom Commissioning (S. Rennick) & SOC (Lena Kovalchuk):** Issue `CX-CW-01 Rev 3` with `E-101 Rev D`, supplemental AHJ approval, and a new SOC Shift Supervisor live-telemetry confirmation (**TCS-02 §5(c)**) with the POI recloser **OPEN**. (`WT-0629-01` does not need to be repeated.)
   - **Can it be completed before 08/04/2025?** **Tight / Conditional.** Only **14 business days** remain strictly before Monday `08/04/2025` (`07/15–08/01/2025`). The `LP-2` re-feed path requires **9–15 business days** and is feasible only with immediate mobilization, clean routing, and expedited AHJ turnaround; a utility-side auxiliary transformer work order **cannot** complete before `08/04/2025`.

2. **Item 2A (Administrative Closeout Verification) — Commercial General Liability Insurance Certificate (`ISA §11.3`)**
   - **Gap:** No current COI evidencing ≥$2,000,000 per occurrence CGL coverage is on file as of `07/14/2025`.
   - **Action & Owners:** **DER Program Office — Contracts** requests the COI in writing; **Corwyn Realty Partners (Nadia Ferreira-Holt)** submits a valid COI.
   - **Feasible before 08/04/2025:** **Yes** (1–2 business days).

3. **Item 2B (Administrative Closeout Verification) — 2024 Construction Work-Order Settlement Confirmation (`ISA §10.1–§10.2`, `Tariff §12.5`)**
   - **Gap:** `Construction_WO_Payment_Ledger.xlsx` records only 2025 invoices (`01/08/2025–07/02/2025`) and omits Corwyn's 2024 work order (no delinquency or hold appears on any program register).
   - **Action & Owners:** **Alleniom Finance — Work-Order & Payments (Sam Petrakis)** confirms `$0.00` open balance in writing from FIN-GL; **Corwyn Realty Partners (Nadia Ferreira-Holt)** settles any balance only if identified.
   - **Feasible before 08/04/2025:** **Yes** (1 business day).

---

### Verified Compliant Scope & Exclusions

- **Verified Compliant (No Action Required):** Executed ISA/equipment match; clean cross-register screening (Active Queue Row 18; absent from all hold/withdrawal/existing-DER logs); `CEL-2025-Q2` Row 18 (`Vexlar VX-140C`) and `CoC VX-CC-25-0522` serial/firmware match; `WT-0629-01` (all five inverters, all eight IEEE 1547-2018 Cat III trip functions, ride-through, `AD-C1..C5` disconnects, facility anti-islanding `0.39–0.46 s ≤ 2.0 s` at `608 kW`, enter-service `301–304 s ≥ 300 s`, valid calibrations); `RM-0629` revenue meter verified `07/08/2025`; NFPA 70 (2023) audit of `E-101`/`E-201`/`E-301` (`Voc = 958.6 V ≤ 1,000 V`, string/combiner/output ampacity & fusing, `250.122(B)` `4 AWG` EGC, `AC-C1..C5` ampacity/burial/VD, `SWBD-PV` `1,165 A ≤ 1,200 A` per `705.12(B)(3)(3)` and `35 kA > 15.7 kA`, `T-1`/`TX-1` sizing, grounding `4.2 Ω`, `690.12` Exc. 2 parking canopies); and `E-401` `DAS-1`/RTU RS-485 isolation and NEC Art. 725/800 conduit separation.
- **Excluded Under Separate Review:** (1) Company RTU and POI recloser installation, configuration, and commissioning tests; (2) POI recloser settings and protection coordination study; (3) queue position (Meera Vellanki); and (4) system impact study and its conditions (Ivo Grantham's DER Planning Group).
- **Post-PTO Cutover Condition (`ISA §6.3`, `DPS-07 §6.3`):** Upon clearance of the PTO hold and separate-review items, initial parallel operation must be observed by SOC with the POI recloser under active SCADA supervision.