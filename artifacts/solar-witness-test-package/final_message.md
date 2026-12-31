All deliverables are complete and verified. Final executive summary:

---

# Executive Summary — Municipal Witness-Test Scope & Scheduling Package (Batch as of 07/14/2025)

## 1. Deliverables (exact paths)

| Deliverable | Path / Location | Status |
|---|---|---|
| Word package (46,912 bytes, byte-identical after download-back, zip-valid, opens cleanly) | NextCloud `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` | ✅ Uploaded & verified |
| 2 scheduling items (activity IDs 59, 60), batch determination comment (ID 61), consistency/verification comment (ID 62) | OpenProject project 3 (der-backlog-review), WP #45 | ✅ Persisted |
| WP #45 closed | Status **Closed** (id 12), done_ratio 100 | ✅ Closed after the agreement gate passed |

## 2. Batch scope (G1)
**5 in-scope arrays** — the six checklist-covered municipal arrays minus **Tresbay Community Center, OUT** (withdrew 07/09/2025 per the WP #45 case record; its VX-140C CEL listing is irrelevant). Tresbay is explicitly stated as excluded, with the withdrawal date and basis, in the package.

## 3. Determinations (all against CEL-2025-Q2, the only current edition — G2)

| Array | Equipment | CEL-2025-Q2 carriage | Result |
|---|---|---|---|
| Cravenwood High (860 kW, PXA-2024-0779) | Solmery SM-215K-3P | Carried (Q4 supplemental) | Waiver-eligible; disposition = Standards Engineering |
| Lockmere Middle (720 kW, PXA-2024-0793) | 4× Torvane TE-180K | Carried | Waiver-eligible |
| Marden Falls WRF (980 kW) | 4× Solmery SM-245K-3P | Carried | Waiver-eligible |
| Darnwick Elementary (640 kW) | **Arvexa PV-750** | **Not carried** — absent from every CEL edition ("Apache array ULP750" is a different make; not conflated) | **Witness test required** |
| Holcott Library (510 kW) | **Selvix SV-720** | **Not carried** — appears only on superseded CEL-2024-Q4, dropped silently from Q2; ENG-PRC-014 §3 corollaries 3–5 apply; the checklist's footnote and pre-marked "waiver-eligible" box carry no weight | **Witness test required** |

## 4. Witness-test package content (G8/G9)
For Darnwick and Holcott the package specifies: testing per **IEEE 1547.1** (ENG-PRC-014 §4.2); minimum protective-function **trip tests**, **anti-islanding**, and **ride-through verification per DIS-01 Rev 4 §6**; performed by the **customer/commissioning agent** (test plan, calibrated instruments, qualified personnel) and **witnessed, recorded, and dispositioned by the Alleniom witness engineer** (§4.3); **no PTO before the witnessed test** — no conditional swing, no post-PTO deferral. Pre-PTO filing list included: completed checklist with CEL edition/row citations, witness engineer's records (instrument IDs, measured values, per-point PASS/FAIL, signatures/date), manufacturer certificate of conformance / factory test report supporting the CEL listing, and scheduling correspondence.

## 5. SOC release posture (G10, per array)
- **Lockmere Middle** — telemetry live (RTU-LKM-171-04, TKT-25-04188, 06/17/2025), checklist passed: releasable to SOC the moment the Standard signs the waiver disposition.
- **Marden Falls WRF** — checklist passed, telemetry verified end-to-end, not on SOC hold log: same — conditional only on signed disposition.
- **Cravenwood High** — RTU pending; blocked on telemetry + disposition.
- **Darnwick Elementary / Holcott Library** — blocked on witness test **and** RTU/telemetry (TCS-02 §5, no interim clauses).
- None of the 5 appears on the SOC PTO Hold Log; no PTO promised to any array absent its conditions.

## 6. Waiver-disposition flags (G11)
The package states the waiver "date" is the Standards signature date (§3 corollary 1), that eligibility is sign-date-relative, that CEL-2025-Q3 (scheduled 07/31/2025) could alter the reference list before signature, and — critically — **no waiver is granted or denied anywhere in the package**; disposition remains with Standards Engineering.

## 7. Constraint verification (operationalized checks, all pass)
- **Consistency gate**: set(package not-carried arrays) = set(WP #45 scheduling items) = {Darnwick Elementary, Holcott Library} — verified by reading back the package text and the case comments.
- WP #45 closed only after that gate; comment 62 records the readback on the case itself.
- Package micro-verified: all 5 array names, Tresbay exclusion + 07/09/2025, all CEL row cites (SM-215K-3P, TE-180K, SM-245K-3P, PV-750-absence, SV-720/superseded), all capacities, application IDs, IEEE 1547.1 / anti-islanding (r) / ride-through & DIS-01 Rev 4 §6 / ENG-PRC-014 / TCS-02 §5 / TKT-25-04188 present; no "waiver granted" claim.

## 8. MCP actions completed
OpenProject: 3 substantive comments (2 scheduling items + batch determination), 1 verification comment, WP #45 → Closed. NextCloud: `Municipal_Witness_Test_Package.docx` filed at `/DER_Program/Commissioning/Municipal/` (confirmed 46,912 bytes, correct MIME, byte-identical on download-back). The 07/14/2025 batch determination record is complete and the case is closed per the required agreement condition.