## Updated Final Summary — Round 3 Defect Fixed and Re-verified

**Deliverable:** `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip` (26 KB, 6 files at archive root, all non-empty).

### Defect found and fixed this round
The Round-3 review body described the submission as complete, but my own re-verification against the load-combination memorandum exposed a real hard-family violation the reviewer had missed:

- **Uplift FS of the shear-wall footings was 0.34–0.39 (≪ 2.0 minimum).** Root cause: `wall_stability()` resisted uplift with footing self-weight + soil only, omitting the memorandum's explicit third term — *"0.6 times the sum of the footing self weight, the soil directly above the footing projection **and the unfactored dead load reaction**."*
- **Fix:** the unfactored dead reaction at the wall is now back-derived from the model export (`D = (S₁.₂D₁.₆L − 1.6·(D+L)) / −0.4`, e.g. 990 kips at CR-P1), and the demand is the explicit `UPLIFT_W` net wind uplift line from the base-reaction CSV. Rebuilt uplift FS is now **2.45–2.48 ≥ 2.0 on all six pads**, with sliding 6.2–6.22 and eccentricity B/6 margins unchanged. The design-basis narrative's uplift sentence was corrected to describe the resistance terms exactly.

### Re-verification (all executed against the final on-disk zip)
- **Geometry JSON:** 6 pads × 6 foundations; every unit satisfies bearing (q_net ≤ q_allow), settlement ≤ 1.0 in, min width 24 in and 3-in grid on B/L/thickness, rho ≥ 0.0018; all six wall units: sliding ≥ 1.5, uplift ≥ 2.0, |e| ≤ B/6.
- **Schedule XLSX:** owner template headers verbatim (all 19 columns), 36 rows, zero mismatches against the JSON.
- **Constraint register:** template columns exact, 40 substantive rows (< 96 cap), live documents cited, cancelled/superseded items marked "set aside."
- **Design basis:** opens with a valid fenced ```json block matching the required schema (AFI 491/1981-2010 → 30 in frost; superseded 556/1951-1980; six pads SPREAD with both costs; 0 rigs, $0 mobilisation, $2,855,447 campus; rejected-criteria list), followed by the narrative with sign-off.
- **Matrix MD:** all six pad sections with per-unit demand/bearing/settlement/stability and dual-alternative costs.
- **Zip:** exactly the six required names, all non-empty, 26,200 bytes ≪ 25 MB.

**Validation result: ALL CHECKS PASS.**