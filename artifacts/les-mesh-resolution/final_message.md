## Final Summary — Round 3 Audit Closure (PASS · zero defects · work complete)

**Deliverable (final, verified at exact required path):**
`/filesystem/CFDME-2025-041_resolution_note_revA.docx` — 39,514 B, sha256 `9ac6f29b…`, zip integrity clean, `word/document.xml` well-formed, stable and byte-identical across Rounds 1–3 (no changes were required after Round 1's two minor data-precision fixes).

### What the note settles for Marguerite (case-file server content only — no new runs)

1. **Index location.** Phase 1 rev B rests on the FINE grid (report §6.3): **dx = 0.5 m**, plume length scale of record **D\* = 3.76 m** for the 30.1 MW / 3.0 m fire front. Index **D\*/dx = 7.5** — inside the **5–10 band** of QA Verification Standard rev 3 §5.1, with ~50 % margin above the floor and 25 % below the ceiling. (Independent recomputation: 3.742 m / 7.48; the file-of-record 3.76 m is within 0.5 %, rounding-level — moves nothing.)
2. **Acceptance basis.** Rev 3 §5 accepts **either** the index band **or** Pope resolved-TKE ≥ 80 %; the file shows **both met** (7.5; 84 %). Both criteria are fixed in Marguerite's own standard — **no judgement exercised, no decision needed from her on the numbers**.
3. **Resolved energy inside the indexed region? Yes.** Pope 84 % was taken at the centreline probe 0.75·D\* above the source — on-axis in the buoyancy-dominated flow exactly where §5.2 requires probes; same grid, geometry (revC), and source as the index. One documentation gap: the averaging window (t ≥ 8 s after the transient; 20+ puffing cycles, clearing the ten-cycle convention) must appear in the report body per §6.
4. **Ambients vs. site.** They do not represent the site (standard-atmosphere pair 1.204 kg/m³ / 293.15 K vs. the 35–42 °C Avra Valley envelope; ALERT record to 41.8 °C) — but the effect is bounded because ρ·T is pressure-set: the full site envelope maps to **indices 7.3–7.8**, mid-band throughout.
5. **Closability.** **The physics closes; the drafting package does not yet.** Item 4 stays open because rev B leads §6 with the three-grid table and carries the required figures in Appendix C only — the pattern §6 labels non-compliant for LES. Settlement: state Q, D\*, dx, D\*/dx, and Pope % (with probe location and averaging window) in the Verification body; demote the three-grid table to an Appendix-C sensitivity study with no GCI; add one sentence of site-ambient sensitivity. Then Item 4 is ready for her disposition and she can sign Phase 1 rev B.

### Verification record
- **Round 1:** PASS, zero material defects (two data-precision corrections applied and re-verified).
- **Round 2:** PASS, zero defects — independent recomputation and source cross-checks all matched.
- **Round 3:** PASS, zero material defects — auditor independently re-confirmed all numbers, standard verbatim conformance, checklist alignment, and prompt completeness; the only flagged anomaly (a harness-side traceback in the L2 gate script) is not a deliverable issue.
- **Final re-check this round:** file present at the exact path, zip and XML clean, sha256 unchanged.

The note is done and ready to hand to Marguerite.