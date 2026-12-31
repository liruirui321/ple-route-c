All four Round-3 defects are fixed, verified end-to-end, and the deliverables are rewritten at their exact paths.

## Updates made (in the single generator, then repackaged)

**Defect 1 + 4 — Takeoff sheet column alignment** (`/tmp/q.py` `price_lines()` and the Takeoff append):
- Each priced row is now written as the 10-field record `[item, type, code, quantity, unit, labor_mh, labor_usd, equipment_usd, material_usd, subcontract_usd]` — exactly the template header.
- Column F now carries true **man-hours** (`mU*q`, e.g. MH-SET = 66.0 MH; PAVE-CUT = 481.15 MH instead of the $ product); column G the labor dollars previously buried in F; H equipment; I material; J subcontract (SUB-HDD rows now put $26,500 etc. in J, zero elsewhere). Verified: row 2 = `(EX-MACH, 227.5 BCY, 3.47 MH, $283.42, $98.05, 0, 0)`; SUB-HDD row = `(0,0,0,0,$26,500)`.

**Defect 2 — Alternatives chain**: no code change needed once Takeoff aligned; re-verified that every one of the 34 Alternatives rows' SUMIFS ranges still exactly cover its Takeoff block, and that re-summing columns G–J from the shipped workbook reproduces each row's labor/equipment/material/subcontract cells to the cent.

**Defect 3 — ACF consistency between workbook and report**: the generator's `rollup()` now computes `base = ROUND(1.16 × (lab+eq+mat+sub), 2)` with every roll-up step rounded at each stage (JOOH 9.5 %, HOOH 4.5 %, profit 40.6 %, bond 1.4914 Holiday, escalation 1.0194, contingency 5 %, SIOH 5.7 %) — the same rounding cascade as the workbook formula chain. Regeneration spot-checked 8 alternative/report pairs across all seven items (e.g., C01/CEDB direct $252,666 / TPC $464,065 / $1,079/ft; C01/OH $84,707 / $155,579 / $362/ft; C05/EMT $27,626 / $50,740 / $338/ft): **workbook recomputed-from-take-off = report tables = Items pull-through, all within tolerance**; the old ~19 % labor-dropped mismatch is gone. `direct = (G+H+I+J)*Markups!$B$9` retained so the 1.16 ACF stays a live input.

## Verification re-run (all pass)

- Zip integrity clean; exactly `conveyance_study.xlsx` + `conveyance_study_report.md` at the zip root.
- All 11 template sheets with exact headers; Findings header = `finding_id, document, location, defect, correction`.
- Exactly one `recommended=Y` per item (C01→OH, C02→HDD, C03→HDD, C04→HDD, C05→EMT, C06→OH, C07→HDD — unchanged after the rate/base fixes; recommendation ordering survived since ACF and roll-ups apply uniformly).
- LaborRates still Mod 5 values with live `loaded_rate` formulas; Markups carries `escalation_factor` 1.0194, bond 1.4914, ACF 1.16, Mod 5 wage determination string — each cell directly drives the Alternatives formulas.
- C01 route 430 ft matches polyline (0.05 %), OH structures on-route; C05 pulls unique per set via PB-01.

Deliverable: **`/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`** (39.7 KB, containing `conveyance_study.xlsx` 37 KB + `conveyance_study_report.md` 14 KB).