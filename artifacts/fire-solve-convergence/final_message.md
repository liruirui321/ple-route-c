All verification passed on the live file. Final close-out summary:

---

## CFDME-2025-041 Transient Solve Disposition — Final Close-Out (Round 3: PASS, zero defects)

### Deliverable (unchanged, at exact required path)
**`/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`** — 43,195 bytes, valid DOCX, dated **10/10/2025**, on firm letterhead with reviewer block (Marguerite Falk, PE #42798) and stamp-holder block (Gordon Selby, PE #48213), and stamp-boundary language: seal limited to the **CFD thermal analysis**; the assembly fire-resistance rating is certified separately by others (Ironwood, 09/29/2025); ASTM E119 endurance is a comparative rating, **not** a wildfire-survival prediction. SI units throughout; simulated time to two decimals; wall clock in h/min; frequencies/periods to two decimals; write interval to four decimals. Final close-out re-verification: **19/19 checks PASS** against the file on disk.

### Substantive dispositions carried in the signed note
1. **Plateau is physical puffing, not numerical stall.** Normative frequency f = 1.5·D^(−1/2) = **0.87 Hz**, period **1.15 s** (D = 3.00 m; Modeling Standard rev 4 §4). Attempt 3's residual plateau oscillated at ~1.15 s (probe 0: ~40 K / ~2.4 m/s p-p) — within **0.41 %** of the exact 1.154701 s; fine-grid study independently recovered 1.15 s.
2. **No steady solution exists** — the plume oscillates at a finite deterministic frequency; residual-tolerance tuning cannot converge it. Setup conforms in all respects except the steady time-control block; k-ε closure also non-conforming vs. §5 LES mandate.
3. **Authorized attempt 4** per the firm reference dictionary: `adjustTimeStep yes`, `maxCo 0.90`, **`maxDeltaT 0.01 s`**, `writeControl adjustableRunTime`, **`writeInterval 0.0462 s`** (T/25, largest allowed), **`endTime 23.09 s`** (20 puffing cycles, shortest allowed), `deltaT 0.001 s` seed, `writePrecision 8`. Full 10-row diff table: every differing entry with both values; only `application` agrees.
4. **Mesh/verification scope:** production mesh (11,214,862 cells, dx 0.5 m, z-top 40 m, revC, conjugate zones); verification covers the **D*/dx = 7.5** basis (band 5–10; Pope 84 % ≥ 80 %) from the fluid-only study; does not cover cell tally, Pope fraction, or conjugate regions — post-solve Pope re-check required.
5. **Carries forward:** geometry, mesh, fireFoam/EDC/fvDOM (32 rays)/ABL inlet stack. Inlet: Uref 8.00 m/s, Zref 6.10 m, z0 0.03 m, d 0.00 m, flowDir (cos 240°, sin 240°, 0). Does not: SIMPLE loop, k-ε, time block.
6. **Cost (Falk linear basis, fine-grid run of record):** rate 345.00 min/40.00 s = 8.63 min/s → one case **3 h 19 min**; six-case matrix **19 h 55 min** solver wall clock, meetable conditionally on all five Falk conditions; caveat: max Courant 0.90 = limit, zero headroom, Δt 2.2e-03 s Courant-limited.
7. **Attempt 3:** **6 h 41 min = 401 min = 2.01×** one authorized case (~3 h 22 min unrecoverable); p-tolerance loosening (1e-06 → 1e-05) disclosed; usable downstream: mesh, inlet/probes, closing narrative, cycle-averaged field as restart IC only.

### Verification record
- Three consecutive independent audits (rounds 1–3), all hard-constraint figures recomputed from raw sources each round; round-1 arithmetic blemish (20 × 1.15 vs. unfolded 1.154701 derivation) and round-2 diff-table omissions (`deltaT`, `writePrecision`, `startFrom` phrasing, 6× display) all remediated and re-verified.
- No other project files altered; checkpoints retained at `/tmp/checkpoint_revA_verified.docx` and `/tmp/checkpoint_revA_round2.docx`.

The disposition stands as final: attempt 3 closed, attempt 4 authorized exactly as specified.