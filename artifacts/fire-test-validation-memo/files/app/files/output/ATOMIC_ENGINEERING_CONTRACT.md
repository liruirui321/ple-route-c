# ATOMIC ENGINEERING CONTRACT — CFDME-2025-041 §7 E119 Companion-Simulation Validation Memo
Prepared 10/10/2025 (Stage 0 reconnaissance, file-server state as of 10/10/2025). Requester: Gordon (for Bianca Rennert's launch question). All paths relative to /app/files.

## 1. Discipline & Task Type
- Discipline: fire-thermal CFD validation / review disposition (Mechanical-adjacent, ASTM E119 thermal-transmission criteria).
- Task type: **Technical Memo (validation rollup) + Review Disposition** feeding one peer-review checklist item (Item 6 of `Firm/QA/Reviews/CFDME-2025-041_peer_review_checklist.docx`) and the §7 stub of `Projects/CFDME-2025-041_Ocotillo_WUI/Reports/CFDME-2025-041_Phase1_report_revB.docx`. NOT a new run, NOT a geometry task, and NOTHING else on the file server changes ("nothing else on it needs changing").

## 2. Exact Deliverables
Produce under `output/` (create if absent):
1. `output/CFDME-2025-041_E119_validation_memo.docx` — the Word memo, signed-off form, Gordon → Bianca/Marguerite, containing AT MINIMUM:
   - Validation line, S/D/E/u_val together per Validation Procedure rev 2 §3: **S = 131 min; D = 118 min; E = S − D = +13 min (sign retained); u_val = ±9 min**, each with units, in that order, on its own line, with citations (test: Red Butte RBFMT-25-0918, 09/24/2025; run: E119 companion simulation on OAS-WUI-01_revC).
   - Geometry-identity determination: the companion run's assembly IS the certified assembly (basis in §5 below).
   - Governing criterion (ASTM E119 single-point, 181 °C rise above 21 °C ambient) and time reached (118 min, TC-6 over tie course; single-point governs because it precedes the 139 °C average criterion at 163 min).
   - Stub adjudication: the S = 131 min stub **stands** (companion CSV single-point-analog crossing interpolates to 131 min; nearest-minute = 131).
   - Adopted D = 118 min and disposition of Bianca's 129 min (client-transmitted calibration revision, kept on record, NOT admissible as D; Path to admissibility stated).
   - Acceptance-criterion comparison: |E| = 13 min vs 0.10·D = 11.8 min → FAILS primary criterion; |E| = 13 min vs u_val = 9 min → exceeds uncertainty → resolved model error.
   - Largest prediction that would have cleared the criterion: S ≤ 129.8 min.
   - Two required comparisons: (a) criterion separation — test 118→163 min = 45 min; run 131→176 min = 45 min (identical) → relative timing well reproduced, error is a uniform +13 min offset on both criteria; (b) governing point above nine-point mean at governance — test: 181 − 96 = 85 °C at 118 min; run: ≈181 − 90 = ≈91 °C at 131 min → tie-bridge contrast over-predicted by ≈6 °C.
   - Where rework belongs (physical/property & tie-path heat-transfer bias removing the +13 min offset — NOT the criterion logic, NOT D) and status: NOT started as of 10/10/2025 (no reissued report, no revised companion run, nothing in the case folders).
   - Phase 1 consequences (see §3 of this contract).
   - WUI section: what the exercise DOES establish (model fidelity to the E119 exposure) and does NOT (any wildfire-survival claim, per Validation Procedure rev 2 §7); the gap-closer (Red Butte WUI confirmatory window 10/27/2025 per Phase 1 report §4.2); required form of any future comparison (E ± u_val vs 10%·D, sames as §3 rollup).
   - Table/figure treatment: if Bianca's 129 min were substantiated by the lab, measured endurance ≥120 min reaches the 2-hour rung and Ironwood/Certification of Record could re-issue at 2 hr; only Red Butte (reissued report, same number "-R1") and Ironwood (Marla Kettering, PE, AZ PE #45106, Certification IWFPE-CERT-25-0374 §4) may act — CFD ME cannot.
   - Stamp statement verbatim: **"CFD thermal analysis only. Fire-resistance rating certified separately by others."**
   - Checklist disposition: memo closes **Item 6**; **Items 2, 3, 4, 5, 7, 9, 10 remain open**.
   - The short paragraph to send Bianca today (may be an appendix or a standalone section; must be present).
2. `output/CFDME-2025-041_bianca_paragraph.docx` (or a clearly-marked copy inside the memo above) — the same-day reply paragraph, consistent with all numbers in the memo.
Mandatory style rules (client-stated, hard): crossing **times** (not triggering samples) to the nearest minute; limits stated as they fall (181 °C / 139 °C rises above 21 °C ambient); every number carries its unit; crossing times ~130 min/176 min style precision only where the file supports it.

## 3. Governing Numbers (pre-computed, auditable)
- Certified D = 118 min (RBFMT-25-0918 §5.2–6: single-point, 181 °C, at TC-6, 118 min; average 139 °C at 163 min, non-governing).
- Companion run: T_unexposed_max rise = 181 °C first reached in the 130→131 min step (interpolated crossing 130.94 min → 131 min to nearest minute); T_unexposed_avg rise 139 °C crossing 176.1 min → 176 min. Stub S = 131 min: **stands**.
- E = 131 − 118 = **+13 min**. 10%·D = 0.10 × 118 min = **11.8 min**. 13 min > 11.8 min → **primary criterion FAIL**. Max clearing prediction: S ≤ 118 + 11.8 = **129.8 min** (also S ≥ 106.2 min on the low side).
- u_val = sqrt(4² + 6² + 5²) = sqrt(77) min = 8.77 min → **±9 min** (Validation Procedure rev 2 §4). |E| = 13 min > 9 min → resolved model error (actionable finding; no unqualified validation claim).
- Separations: test 163 − 118 = **45 min**; run 176 − 131 = **45 min** → identical.
- Governing-point-vs-mean gap: test 181 − 96 = **85 °C** at 118 min; run ≈181 − 90 = **≈91 °C** at 131 min.
- If D were ever reissued at 129 min: E = 131 − 129 = +2 min, |E| ≤ 12.9 min and ≤ 9 min u_val would make the record look like a silent pass — this is precisely why §6 of the procedure bars the substitution.

## 4. Optimization Objective (O')
No sizing/routing objective. Objective = correct disposition: report E ± u_val honestly against 10%·D and identify the cheapest physical corrective action (thermal-path bias audit: tie-course conduction idealization, thermo-physical properties, cavity heat transfer) that brings |E| ≤ 11.8 min without touching D. Feasibility check = arithmetic re-runnable from the two source files (see §6).

## 5. Key Data Sources & Traps
- `Projects/CFDME-2025-041_Ocotillo_WUI/Validation/RedButte_E119_test_report_20250924.pdf` — §§1, 3.2, 4, 5: governing criteria, TC-6-over-tie fact, 118 min / 163 min, 21 °C ambient. **D source of record.**
- `Projects/CFDME-2025-041_Ocotillo_WUI/Validation/Ironwood_certification_memo_20250929.pdf` — 1-hr rating, 2-min shortfall vs 2-hr rung, amendment rule §4 (§4: only Red Butte reissue + Ironwood re-issue may alter), WUI-limitation §5.2.
- `Projects/CFDME-2025-041_Ocotillo_WUI/Validation/E119_companion_sim_results.csv` — S source. TRAPS: (a) `T_tie_C` is simulation-internal, NOT the single-point analog — the analog is `T_unexposed_max_C`; (b) header crosswalk maps to §5.1/§5.2 criteria; (c) rise = value − 21 °C.
- `Projects/CFDME-2025-041_Ocotillo_WUI/Validation/burn_data_original_vs_revised.csv` + `Correspondence/20251009_Rennert_revised_burn_data.eml` — the 129 min figure: client-transmitted post-test TC-6 calibration narrative, NO lab reissued report "-R1", NO calibration certificate in file, NO supersession statement ⇒ inadmissible as D per Validation Procedure rev 2 §6. Pressure to call it "validated" for Friday's launch is exactly the scenario §6 anticipates.
- `Firm/QA/CFDME_Validation_Procedure_rev2.pdf` — governing procedure: §3 reporting form (E = S − D, sign kept, S/D/E/u_val in one line), §4 defaults (4/6/5 → ±9 min), §5 acceptance |E| ≤ 10%·D + two secondary tests, §6 D-source rule, §7 WUI scope limitation, §9 stamp text.
- `Firm/QA/Reviews/CFDME-2025-041_peer_review_checklist.docx` — Item 6 is the item this memo closes; Items 2,3,4,5,7,9,10 stay open.
- `Projects/CFDME-2025-041_Ocotillo_WUI/Reports/CFDME-2025-041_Phase1_report_revB.docx` — §7 stub ("S = 131 min"), §4.2 (E119 ≠ wildfire; Red Butte confirmatory window 10/27/2025), §9 stamp block.
- Geometry identity (settles "same assembly?"): **YES** — run/mesh/case files (`Case/logs/log.snappyHexMesh_20251009.txt`: OAS-WUI-01_revC; deliverable manifest: "Geometry of record … revC"; Phase-1 report §3.4–3.5) match the Ironwood certified geometry = Red Butte §2 geometry = drawing `Geometry/OAS_wall_assembly_section.png` (OAS-WA-305mm-DW Rev A: 50/205/50 mm = 305 mm overall, 9-gauge/3.8 mm galv. truss ties 600 mm o.c., 25 mm embedment, siliceous concrete). TRAPS: (a) revD (`OAS-WUI-01_revD.FCStd`, Trevor 10/09 email: +610 mm parapet, total 3355 mm, 50 mm cap, 25 mm drip) post-dates mesh build, is NOT in the run, and is a deviation from the certified geometry → outside current certification scope; (b) two drawing IDs (OAS-WA-305mm-DW ≡ OAS-WUI-01 revC) are the same wall.
- Temperature units: everything °C-based with °F equivalents in the test report; criterion 181 °C(325 °F)/139 °C(250 °F). Do not mix.
- No check-script/oracle exists in the workspace (nothing matching oracle/validate/check*.py); verification is manual, per §7 below.

## 6. Hard Constraints (G = 1) — any single break caps/zeroes the score
1. D = **118 min** adopted; Bianca's 129 min recorded but NOT used as D (Validation Procedure §6). Any deliverable using 129 as D fails.
2. Governing criterion = single-point (181 °C above ambient), reached at **118 min**; earlier-of-two rule stated.
3. Rollup line must read S = 131 min, D = 118 min, E = **+13 min** (positive sign, "simulation over-predicts"), u_val = **±9 min**, in that order, each with units, plus test-report and run citations. No "validated/agrees/confirmed" substituting the numbers.
4. Verdict must be: primary criterion **FAIL** (13 min > 11.8 min) AND |E| > u_val (13 min > 9 min) → resolved model error, actionable finding; NO unqualified validation claim; the Friday "validated against the certified test" language must be qualified accordingly.
5. Times reported as crossings to nearest minute: 131 min (run single-point analog) and 176 min (run nine-point analog); 45 min separations both sides; +13 min uniform offset; largest clearing prediction **129.8 min**. Limits as they fall: 181 °C and 139 °C rises over 21 °C ambient; every number carries a unit.
6. Geometry determination must conclude: run assembly = certified assembly (revC), with the multi-source basis above; revD flagged as out-of-certification-scope deviation, not retro-fitted.
7. WUI boundary: memo states the validation covers E119 fidelity only; gap-closer = Red Butte WUI confirmatory test 10/27/2025; any future comparison reported as E ± u_val vs 10%·D.
8. Rating-revision authority: 2-hr rung reachable only if 129-min value lab-substantiated; only Ironwood (Kettering, AZ PE #45106) re-certifies, on a Red Butte reissued report; CFD ME stamp verbatim: "CFD thermal analysis only. Fire-resistance rating certified separately by others."
9. Disposition: Item 6 closes; Items 2, 3, 4, 5, 7, 9, 10 remain open. No other file server changes; no new runs/tests invented; deliverables live under `output/` in .docx form.

## 7. Verification Plan for the Independent Auditor
1. Re-derive D from `RedButte_E119_test_report_20250924.pdf` §5 (118 min / TC-6 / 163 min) and confirm the memo cites it.
2. Re-run the crossing extraction on `E119_companion_sim_results.csv` (rise = value − 21 °C): first crossing of T_unexposed_max ≥ 181 °C in 130→131 min (interp 130.94); T_unexposed_avg ≥ 139 °C in 176→177 min (interp 176.1). Confirm memo rounds to 131/176 and does NOT use T_tie.
3. Check arithmetic in the memo: 131 − 118 = +13; 0.10 × 118 = 11.8; 118 + 11.8 = 129.8; 163 − 118 = 45; 176 − 131 = 45; 181 − 96 = 85 °C; ≈181 − 90 ≈ 91 °C; u_val = √77 = 8.77 → ±9 min. Sign of E and "over-prediction" wording present.
4. Confirm .docx format of every memo deliverable, single-line S/D/E/u_val rollup, all quantities unit-bearing, times-to-nearest-minute, and verbatim stamp text.
5. Confirm the memo closes only checklist Item 6 and lists 2/3/4/5/7/9/10 as open; confirms no other workspace file was modified (diff against pre-task state, files under `output/` are the only additions); confirm the Bianca paragraph uses the same numbers and does not concede "validated" language.
6. Confirm geometry-identity basis paragraph cites ≥2 of: snappy log revC source line, manifest revC-of-record note, Ironwood §1.2 table vs drawing PNG dimensions (305 = 50+205+50), and flags revD as post-run deviation.
