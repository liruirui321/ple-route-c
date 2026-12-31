The deliverables are complete and verified (the error was a typo in my throwaway check snippet, not in the files). All render checks passed. Here is the final summary.

---

## Executive Summary

### Deliverables
| File | Content |
|---|---|
| `output/CFDME-2025-041_E119_validation_memo.docx` | The Word validation memo (8 pages, 2 tables, 13 numbered sections + Appendix A) — Gordon Selby, PE → Margaret Falk peer-review file, dated 10/10/2025. Renders cleanly; verified page-by-page. |
| `output/CFDME-2025-041_bianca_paragraph.docx` | Standalone paste-ready paragraph to Bianca (also reproduced as Appendix A of the memo, word-for-word identical). |
| `output/ATOMIC_ENGINEERING_CONTRACT.md` | Stage 0 contract (pre-existing scaffold). |

No file elsewhere on the file server was altered — the memo, checklist, and report remain as found.

### Key engineering results (all computed in Python from the companion CSV and Red Butte report; zero new runs/tests)
- **Geometry identity: YES** — the run (`log.snappyHexMesh_20251009.txt` → OAS-WUI-01 **revC**, manifest "geometry of record revC") is the certified revC geometry (Ironwood §1.2 / Red Butte §2 / dimensioned drawing OAS-WA-305mm-DW Rev A: 50/205/50 = 305 mm, 9-gauge 3.8 mm truss ties, 600 mm o.c., 25 mm embed). RevD (+610 mm parapet, 3355 mm) post-dates the mesh build, is **not** in the run, and sits outside certification scope.
- **Governing criterion**: ASTM E119 single-point, 181 °C (325 °F) above 21 °C ambient → reached at **118 min** at TC-6 over the tie course (nine-point 139 °C-rise criterion came later at 163 min; earlier-of governs) → **D = 118 min**.
- **Stub S = 131 min STANDS**: `T_unexposed_max` crosses 181 °C rise inside the 130→131 min bin (interp 130.94 → 131 min nearest). Trap avoided: `T_tie_C` is a simulation-internal channel with no thermocouple analog.
- **Rollup and verdict**: E = S − D = **+13 min**; acceptance criterion |E| ≤ 0.10·D = **11.8 min** fails; u_val = ±9 min (RS(4²+6²+5²) rounded per Procedure rev 2 §4) also exceeded → resolved model error, **no unqualified "validated" claim**. Largest prediction that would have cleared: **S ≤ 129.8 min** (band 106.2–129.8 min; run misses the upper bound by 1.2 min).
- **Bianca's 129 min**: recorded, **not adopted as D** — client-transmit TC-6 calibration fix with no reissued lab report (no "-R1"), no calibration certificate, no supersession statement (Procedure §6). If ever substantiated at 129 min: E = +2 min (passes), measured endurance clears the 120-min rung → 2-hour re-certification is conceivable, but **only Ironwood (Marla Kettering, PE #45106), on a Red Butte reissued report,** may act — not the CFD ME.
- **Comparison diagnostics**: criterion separation identical at **45 min in both test and run** → tempo structure exactly reproduced; the +13 min is a uniform time-shift. Governing-point-above-nine-point-mean gap: **85 °C in test vs ≈91 °C in run** → tie-bridge contrast over-predicted ≈6 °C.
- **Rework**: belongs on the physical thermal path (tie-course conduction idealization, printed-concrete properties, cavity radiation/convection), **not** criterion logic or D. **No rework started as of 10/10/2025** (no revised case setup, no newer run log, no "-R1" in the Validation folder).
- **WUI boundary**: the exercise establishes fidelity to the E119 exposure only — nothing about wildfire survival. Gap closer: Red Butte **WUI confirmatory test, 10/27/2025 window**. Every future comparison must be reported as **E ± u_val against a 10 %·D criterion** (S/D/E/u_val rollup, no yes/no).
- **Checklist disposition**: closes **Item 6** only (validation as E ± u_val vs acceptance criterion). Items **2, 3, 4, 5, 7, 9, 10 remain open** (item numbers verified against the actual checklist docx; stamp language "CFD thermal analysis only. Fire-resistance rating certified separately by others." confirmed verbatim).
- Launch sentence approved for Friday (in memo §13), with "validated" and "certified 2-hour" expressly not approved on today's file.