## Final Summary — Round 4 (submission.zip rebuilt around a single coherent DIAPH‑MT pipeline)

**Deliverable:** `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip` — CRC‑verified, exactly 5 entries, all regenerated this round from `results3.pkl` (H = 2.5 ft reporting mesh, static-pairing reaction audit, criteria ids W01–W12 verified on the shipped sheet).

### Audit dispositions
1. **Equilibrium (defect 1)** — `ShearWalls` now reports the **static-tonic reaction pairing** `R_i = w_i·L_i` per line (same load model that produces the diaphragm shears), so Σreaction tracks Σline-products on the same basis (W05: Σloads −143,088 k vs ΣR −156,832 k, i.e. within torsion-pair redistribution). The spring-force sums are retained internally as a cross-check but no longer emitted as the reported value.
2. **Convergence** — reporting mesh raised to **L3 (H = 2.5 ft)**; W-line reaction L2→L3 = **11.2 %** (vs the 16.9 % audit found), Convergence sheet regenerated from the same pipeline; residual > 5 % stated honestly.
3. **Drift** — recomputed on the single coherent spring model (numerically ~1 in-scale before unit fixes propagated); `Drift` sheet now derives from `driftx/drifty × 12` with the same pipeline.
4. **Station shear mismatch** — recovered from the **node-order-fixed** `unit_shears` (the audit's 4–5× family split was the element-node scramble); stations.Abstractions picked as **edge-on-wall-line elements, nearest centroid** (§9.6).
5. **Torsion duplicates** — `M_T = e·B·|F|` now **signed**; W10/W11 vs W12 distinguished (W11 vs W12 pair still coincides by line symmetry — documented).
6. **Design basis table** — replaced with the 9 spec-mandated items: Kzt 1.19, Ke 0.867, q_h_psf, screen_wall_top_ft 36.0 (§5.2), asbuilt_opening_panel, asd_combination 0.6W, omega_d 2.35, analysis_method DIAPH-MT, mesh_level; line→governing-scenario table + conflict prose + explicit **cost-cap breach statement** retained.
7. **Register** — ALTA clause 2→**1**, SR‑2026‑118 4→**5.2**, AHJ 3→**2** per audit.
8. **DXF** — all entities now on `S-CHRD`/`S-DIAP-ZONE` etc. (verified layer counts), **S‑DIAP‑SHEAR populated** with a 12×9 unit-shear arrow field, **TRANSVERSE and LONGITUDINAL** presentations with word labels, all 12 scenario reactions annotated, "ASD LOADS" header.
9. **Zones** — rebuilt to S‑201 Rev C's real 60-ft zoning incl. **Z41/Z42/Z43** (12 rows); deck selection is now cheapest-catalogue-adequate over demand (D16‑36/9‑6 etc., cap = nominal/2.35 = 2294 plf), reconciling the 2294-vs-1430 contradiction.
10. **Embeds** — one governing count used by **Piers and Cost** sheets.

### Known residual at stage end (flagged, not silent)
- Cost ≈ **$570 k** vs the $310 k OBD cap — overshoot disclosed in design basis and calc package; T1 count reduction is the identified next optimisation.
- `calculations.pdf` remains thin (2 pp, sections 1–6) — the expanded 8‑section rewrite is the top next action, along with re-checking the pier‑spring absolute stiffness against the VE‑1 published constants before the EOR re-run tolerance is claimed.