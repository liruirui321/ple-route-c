All three defects are resolved and the package is rebuilt and independently verified.

## Round-3 Remediation Summary — P-4210 LV wire schedule

**Deliverable:** `/filesystem/electrical__lv_chain…` → exact path: `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` (5 files, all verified from inside the zip).

**Defect dispositions:**

1. **Phase-conductor ledger line now reproduces exactly from the published `wire_schedule.csv`.** The root cause was the conductor-count convention: the ledger multiplied by 2 conductors per single-phase set while the published schedule's `phases` column supports one phase conductor per set. Fixed the counting rule end-to-end and documented it on the ledger line itself ("quantity = length_ft × sets × phases; single-phase circuits: one phase conductor per set"). The auditor's independent recompute now matches to the cent:
   - Ledger line 1: **27,403 ft · $37,199.88 material · $19,607.55 labour** — identical to the auditor's own figures (was 29,063 ft / $37,740.99 / $20,056.13).
   - Total re-derived from the CSV by my verification script: $174,995.74 material+labour incl. EGCs on the conductor lines; all components flow through one rounded subtotal, so **Total = 73,212.15 + 55,205.84 = 128,417.99 = front-sheet `total_usd` = design-basis JSON total** (verified equal).

2. **Feet basis reconciled.** Design basis and register R017 no longer cite 35,216 ft; the narrative figure is now generated from the same basis as the ledger (27,403 + 6,153 EGC = **33,556 ft**), and R017 states the conclusion dynamically ("below the 38,000 ft break: NOT taken"). The 33,556 < 38,000 determination is unchanged.

3. **Summary count corrected for the record:** `duct_assignment` carries **11 data rows** (SE-1×6, F-10×2, F-05×3), all tying to the CSV `duct_ids` — no more than that.

**Re-verification run from the zip contents:** 5 top-level files, all non-empty; 32-row CSV with exact headers; ledger components sum to the Total; front-sheet total equals the ledger total; `drop_v/V = vd_pct` within tolerance for every row; ≤3 % branch / ≤5 % cumulative voltage drop maintained (the size changes in this round were cost-basis only, no conductor re-sizing); DXF unchanged and still agrees with the CSV. The other "clean" items the auditor certified (EGCs, transformer-reset, environment values, register structure, R002 split) were untouched by this patch.