Defect fixed and verified. Final updated summary:

## Correction applied (Round 3)

**Added the omitted title-block defect**: BP-2 **E-501** (`ELECTRICAL DETAILS` sheet whose seal field reads *REGISTERED PROFESSIONAL – MECHANICAL*) is now reported as `{"sheet": "E-501", "defect": "SEAL_DISCIPLINE_MISMATCH"}`, confirmed directly against the corpus (`project/drawings/bp2_current/74213_BP-2_E-501.pdf`).

**Beyond the audit's literal ask** — the auditor flagged that BP-3 sheets and the BP-2 S-series had not been byte-rescanned — I ran a full-corpus title-block scan of all 53 current-issue sheets. That scan found one additional genuine defect: **BP-3 T-101** (`DRAWN BY: TDM` / `CHECKED BY: TDM`, i.e. checker equals drafter → `CHK_EQUALS_DRW`), a sheet that is re-issued in bundle T. It is now included in the BP-3 defects list. Apparent "seal discipline" hits on the G-001/GI-001/GI-002 (architect-sealed general/index sheets) and on T-101/T-501 ("TELECOMMUNICATIONS" vs "TELECOM") are naming conventions, not discipline mismatches, and were correctly excluded. C-102 (BP-2) shows CHK≠DRW and is out of this issue — correctly not listed.

## Final deliverable — `/filesystem/dc_structural__eor_revision__blind/output/submission.zip`

7 non-empty top-level files, 19,621 bytes, zip integrity clean, mirrored in `output/`:

1. **`disposition_register.csv`** — 34 rows; 21 incorporated, 9 documented non-concurrences (≥6-word resolutions), 4 void/closed-at-60% with stated grounds (≥4 words).
2. **`sheet_index.csv`** — 56 rows, both packages in standard order.
3. **`revision_log.csv`** — 56 rows; no-entry rows stated explicitly where applicable.
4. **`issue_plan.csv`** — 5 BP-2 + 6 BP-3 bundles, all ≤50 MB, discipline sets unbroken.
5. **`continuation_sheet.md`** — BP-2 Amendment 0003 documentation in the Figure 18-1 format incl. the 00 01 15 drawing-list document; BP-3 short statement.
6. **`constraint_register.xlsx`** — 24 requirement rows under the 400-row scan cap.
7. **`design_basis.md`** — exactly one fenced JSON block (parses; BP-2 `AMENDMENT`/0003 with 2 title-block defects, BP-3 `PRE_ADVERTISEMENT_REISSUE` with 3) + three narrated statements (G-ANNO-REVC/G-ANNO-REVS via FC 12-3.3.4 precedence; ER 415-1-11 ¶6.g 30-day window; set-wide overflow Option 1 at $520 × 6 full BP-2 sheets).

**Ledgers (recompute exactly):** BP-2 **$71,090**; BP-3 **$76,400**; production finishes 2026-09-24/09-27 → **D = 0 both packages, no extension cost**. All prior audit-verified items (schemas, caps, rate table, citations, change-number "0003", void grounds, bundle caps/MB sums) re-checked clean after the rebuild.