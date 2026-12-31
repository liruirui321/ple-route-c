#!/usr/bin/env python3
"""Build the CFDME-2025-041 §7 E119 validation memo + Bianca paragraph docx files."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def base_doc():
    doc = Document()
    for s in doc.sections:
        s.left_margin = Inches(1); s.right_margin = Inches(1)
        s.top_margin = Inches(0.9); s.bottom_margin = Inches(0.9)
    st = doc.styles['Normal']
    st.font.name = 'Calibri'; st.font.size = Pt(10.5)
    return doc

def h(doc, text, size=12, bold=True, space_before=10, color=(0x1F,0x3B,0x57)):
    p = doc.add_paragraph()
    r = p.add_run(text); r.bold = bold; r.font.size = Pt(size)
    r.font.color.rgb = RGBColor(*color)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(3)
    return p

def para(doc, text, bold=False, italic=False, space_after=5):
    p = doc.add_paragraph()
    r = p.add_run(text); r.bold = bold; r.italic = italic
    p.paragraph_format.space_after = Pt(space_after)
    return p

def line(doc, text, indent=0.25, bold=False):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(indent)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text); r.bold = bold
    r.font.name = 'Consolas'; r.font.size = Pt(10.5)
    return p

def bullet(doc, text, bold=False):
    p = doc.add_paragraph(style='List Bullet')
    r = p.add_run(text); r.bold = bold
    p.paragraph_format.space_after = Pt(3)
    return p

# ============================================================
# MEMO
# ============================================================
doc = base_doc()

para(doc, "THE CFD MECHANICAL ENGINEER, LLC — Tucson, Arizona", bold=True, space_after=0)
p = para(doc, "Technical Memorandum — Validation Rollup", bold=True)
p.runs[0].font.size = Pt(15)
para(doc, "CFDME-2025-041 · Ocotillo Additive Structures — WUI Wildfire, Phase 1 · Phase 1 Report rev B, §7", space_after=8)

hdr = [
    ("TO:", "Marguerite Falk, PE — Technical Director & Reviewing Engineer (AZ PE #42798); Bianca Rennert, VP Product Marketing, Ocotillo Additive Structures"),
    ("CC:", "Trevor Buckhalter, Founder & CEO, Ocotillo Additive Structures"),
    ("FROM:", "Gordon Selby, PE — Owner & Principal Engineer (AZ PE #48213)"),
    ("DATE:", "10/10/2025"),
    ("RE:", "E119 companion-simulation validation statement for Phase 1 Report rev B §7; disposition of peer-review checklist Item 6; validation language for the Friday launch materials"),
    ("SOURCES:", "Red Butte Fire & Materials Testing Report RBFMT-25-0918 (test and issue 09/24/2025); Ironwood Certification Memorandum IWFPE-CERT-25-0374 (09/29/2025); companion-run output E119_companion_sim_results.csv (mesh log log.snappyHexMesh_20251009.txt, source geometry OAS-WUI-01_revC); client transmittal of revised burn data (B. Rennert e-mail, 10/09/2025) with burn_data_original_vs_revised.csv; drawing OAS-WA-305mm-DW Rev A (09/15/2025); CFD ME QA Validation Procedure rev 2 (CFDME-QA-VAL-002); peer-review checklist dated 10/09/2025."),
]
tbl = doc.add_table(rows=len(hdr), cols=2)
tbl.autofit = False
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
tblPr = tbl._tbl.tblPr
layout = OxmlElement('w:tblLayout'); layout.set(qn('w:type'), 'fixed'); tblPr.append(layout)
grid = tbl._tbl.find(qn('w:tblGrid'))
for gc, w in zip(grid.findall(qn('w:gridCol')), (Inches(1.0), Inches(5.4))):
    gc.set(qn('w:w'), str(int(w.twips)))
for i,(k,v) in enumerate(hdr):
    c0 = tbl.cell(i,0); c1 = tbl.cell(i,1)
    c0.width = Inches(1.0); c1.width = Inches(5.4)
    r0 = c0.paragraphs[0].add_run(k); r0.bold = True; r0.font.size = Pt(10)
    r1 = c1.paragraphs[0].add_run(v); r1.font.size = Pt(10)
doc.add_paragraph()

# 1
h(doc, "1. Purpose and Bottom Line")
para(doc, "This memo settles whether the E119 companion simulation may be described, in Friday\u2019s launch materials, as \u201cvalidated against the certified test,\u201d and supplies the §7 validation section of Phase 1 Report rev B. "
"The bottom line, stated numerically per Validation Procedure rev 2 §3 rather than yes/no:")
line(doc, "S  = 131 min   (companion simulation prediction; E119 companion run on OAS-WUI-01_revC)")
line(doc, "D  = 118 min   (certified test of record; Red Butte report RBFMT-25-0918, 09/24/2025)")
line(doc, "E  = S \u2212 D = +13 min   (simulation over-predicts endurance; sign retained)")
line(doc, "u_val = \u00b1 9 min   (validation uncertainty, RS(4\u00b2 + 6\u00b2 + 5\u00b2) = RS(77) = 8.8 min, reported to whole minutes per Procedure §4)")
para(doc, "The assembly in the run IS the assembly the Ironwood certification covers (Section 2). The certified governing result is the "
"ASTM E119 single-point criterion, 181 \u00b0C above the 21 \u00b0C initial ambient, reached at 118 min (Section 3). The stub value S = 131 min stands "
"(Section 4). The rollout fails both gates: |E| = 13 min exceeds the acceptance criterion 0.10 \u00b7 D = 11.8 min, and |E| = 13 min exceeds "
"u_val = \u00b19 min, so the discrepancy is resolved as a model error and an actionable finding, not scatter (Section 6). Bianca\u2019s 129 min figure is "
"recorded but is NOT admissible as D and is not used (Section 5). The honest launch sentence is in Section 13 and Appendix A.")

# 2
h(doc, "2. Geometry Identity: Is the Run\u2019s Assembly the Certified One?")
para(doc, "Determination: YES. The companion simulation was run on the certified geometry. The finding rests on independent, converging sources:")
bullet(doc, "Run provenance: the mesh-build log (log.snappyHexMesh_20251009.txt, 10/09/2025) names its source geometry OAS-WUI-01_revC (outer leaf, inner leaf, cavity, ties, slab,\n grade, plume source all built from revC solids), and the Phase 1 deliverable manifest records \u201cgeometry of record for all Phase 1 deliverables is\n OAS-WUI-01_revC\u201d, meshed 10/09/2025. The CSV crosswalk states the run is of OAS-WUI-01_revC.")
bullet(doc, "Certified geometry: Ironwood certification IWFPE-CERT-25-0374 §1.2 reproduces the Red Butte report §2 geometry as the certified geometry \u2014 two 50 mm siliceous-concrete\n leaves, 205 mm open-air cavity (no fill), 305 mm overall (50/205/50), continuous 9-gauge (3.8 mm) galvanized truss ties at 600 mm o.c., 25 mm embedment each leaf, and states that\n any deviation from the tabulated geometry is outside the scope of the certification.")
bullet(doc, "Dimensioned drawing: OAS_wall_assembly_section.png (Assembly ID OAS-WA-305mm-DW, Drawing Rev A, 09/15/2025) shows the same 50 mm / 205 mm / 50 mm = 305 mm overall section,\n the same tie schedule (9-gauge, 3.8 mm galvanized steel, truss-type continuous triangular zigzag, 600 mm o.c., 25 mm embedment each leaf), and the same siliceous-concrete material set.\n Drawing ID OAS-WA-305mm-DW and model ID OAS-WUI-01 revC are the same wall.")
bullet(doc, "Test specimen: Red Butte RBFMT-25-0918 §2 describes the same assembly as built (3.05 m \u00d7 3.05 m specimen, 50/205/50 mm, open air cavity, continuous truss ties 9-gauge 3.8 mm,\n 600 mm o.c., 25 mm embedment).")
para(doc, "Exception flagged: revD. Trevor Buckhalter\u2019s 10/09/2025 e-mail transmits OAS-WUI-01_revD (added 610 mm hollow parapet, total height 3355 mm, 50 mm coping cap,\n 25 mm drip). revD post-dates the mesh build, is NOT in the companion run, and is a deviation from the certified §1.2 geometry; it is therefore outside the current\n certification scope and is in no way retrofitted onto the validation below. It changes nothing in the run, the tested specimen, or the rating.", bold=False)

# 3
h(doc, "3. Governing Criterion and Time Reached (Certified Test)")
bullet(doc, "Two ASTM E119 thermal-transmission criteria apply to the non-load-bearing wall of RBFMT-25-0918: the nine-thermocouple average rise not to exceed 139 \u00b0C (250 \u00b0F) above\n initial ambient, and any single thermocouple rise not to exceed 181 \u00b0C (325 \u00b0F) above initial ambient (report §1; initial ambient 21 \u00b0C per §3.4). Per ASTM E119, the EARLIER of the\n two criteria governs the reported endurance.")
bullet(doc, "The single-point criterion \u2014 181 \u00b0C (325 \u00b0F) above the 21 \u00b0C ambient \u2014 was reached at 118 min after test start at thermocouple TC-6, which sits directly over a\n horizontal course of the 3.8 mm truss ties (report §§3.2, 5.2, 5.3). That is the governing criterion; D = 118 min.")
bullet(doc, "The average-rise criterion \u2014 139 \u00b0C (250 \u00b0F) above ambient across TC-1\u2026TC-9 \u2014 was reached at 163 min, 45 min later, and is non-governing (report §5.1). At the\n governing moment (118 min) the nine-thermocouple mean rise stood at approximately 96 \u00b0C.")
bullet(doc, "Ironwood IWFPE-CERT-25-0374 §2 adopts the same earlier-of result: measured fire endurance 118 min; 1-hour rating certified.")

# 4
h(doc, "4. The Simulation Prediction S, and Disposition of Bianca\u2019s 129-Minute Figure")
para(doc, "S and the stub value. The companion CSV crosswalk maps T_unexposed_max_C to the single-point analog of the run. The rise above the 21 \u00b0C initial temperature "
"first reaches 181 \u00b0C inside the 130\u2013131 min sampling step (T(t=130 min) rise = 179.5 \u00b0C; T(t=131 min) rise = 181.1 \u00b0C); linear interpolation places the crossing at "
"130.94 min, i.e. 131 min to the nearest minute. The §7 stub value S = 131 min therefore STANDS as written. Trap noted for the record: T_tie_C is the embedded tie\u2019s "
"interior temperature, a simulation-internal channel with no thermocouple equivalent; it crosses the 181 \u00b0C rise line near 101 min and is NOT the single-point analog. "
"The nine-point average analog (T_unexposed_avg_C) crosses the 139 \u00b0C rise line in the 176\u2013177 min step, interpolated 176.1 min \u2192 176 min to the nearest minute.")
para(doc, "Bianca\u2019s 129 min. Ms. Rennert\u2019s 10/09/2025 transmittal (with burn_data_original_vs_revised.csv) reports single-point endurance of 129 min after a post-test "
"TC-6 calibration correction. Disposition per Validation Procedure rev 2 §6: RECORDED, NOT ADOPTED AS D. The rule requires a reissued report from the laboratory of record "
"bearing the same number with an amendment sequence (e.g., \u201c-R1\u201d) and signed reason for revision; a calibration certificate for the instrument at issue; and an explicit "
"supersession statement. None of the three is in the file: no \u201c-R1\u201d exists, no calibration certificate accompanies the transmittal, and no supersession statement issues "
"from Red Butte. A client-transmitted, client-applied calibration narrative is not a laboratory revision. D = 118 min stands as the certified value; the correction is filed "
"in the correspondence folder as a client amendment request to Red Butte. Path to admissibility: Red Butte reissues RBFMT-25-0918 as RBFMT-25-0918-R1 with the traceable TC-6 "
"calibration certificate and supersession language; only then may D be re-stated, and only Ironwood may re-act on it (Section 11).")

# 5
h(doc, "5. Validation Rollup (Validation Procedure rev 2 §3 form)")
para(doc, "S, D, E, and u_val on a single rollup, in that order, each with units, with citations:", space_after=3)
roll = [
    ("S", "S  = 131 min", "companion E119 simulation on OAS-WUI-01_revC (E119_companion_sim_results.csv; single-point analog crossing interpolated 130.94 min \u2192 131 min)"),
    ("D", "D  = 118 min", "certified test of record: Red Butte RBFMT-25-0918, 09/24/2025, §5.2\u20135.3 (single-point 181 \u00b0C rise above 21 \u00b0C ambient at TC-6)"),
    ("E", "E  = S \u2212 D = +13 min", "simulation over-predicts endurance by 13 min; sign retained per Procedure §3"),
    ("u_val", "u_val  = \u00b1 9 min", "RS(4\u00b2 + 6\u00b2 + 5\u00b2) = RS(77) = 8.8 min \u2192 reported \u00b19 min per Procedure §4 defaults (u_num \u00b14 min, u_inp \u00b16 min, u_exp \u00b15 min)"),
]
t2 = doc.add_table(rows=len(roll)+1, cols=2)
t2.style = 'Table Grid'
t2.autofit = False
from docx.oxml.ns import qn as _qn
from docx.oxml import OxmlElement as _OE
_pr = t2._tbl.tblPr
_lay = _OE('w:tblLayout'); _lay.set(_qn('w:type'), 'fixed'); _pr.append(_lay)
_grid = t2._tbl.find(_qn('w:tblGrid'))
for _gc, _w in zip(_grid.findall(_qn('w:gridCol')), (Inches(2.2), Inches(4.2))):
    _gc.set(_qn('w:w'), str(int(_w.twips)))
for j,(hd) in enumerate(["Quantity","Value and citation"]):
    tt = t2.cell(0,j).paragraphs[0]
    r=tt.add_run(hd); r.bold=True; r.font.size=Pt(10)
for i,(k,v,c) in enumerate(roll):
    cell0 = t2.cell(i+1,0); cell1 = t2.cell(i+1,1)
    cell0.width = Inches(2.2); cell1.width = Inches(4.2)
    r0 = cell0.paragraphs[0].add_run(k); r0.bold=True; r0.font.size=Pt(10)
    r1 = cell1.paragraphs[0].add_run(v); r1.font.size=Pt(10)
para(doc, "")

# 6
h(doc, "6. Acceptance Comparison and Verdict")
bullet(doc, "Primary criterion (Procedure §5): |E| \u2264 0.10 \u00b7 D. Here 0.10 \u00b7 D = 0.10 \u00d7 118 min = 11.8 min. |E| = 13 min > 11.8 min \u2192 PRIMARY CRITERION NOT MET (FAILS).")
bullet(doc, "Secondary test 1: |E| vs u_val. |E| = 13 min > u_val = 9 min \u2192 the discrepancy EXCEEDS the validation uncertainty and is RESOLVED AS A MODEL ERROR \u2014 an actionable\n finding, not scatter. It may not be waved through as measurement noise.")
bullet(doc, "Secondary test 2: sign of E vs physical expectation. E = +13 min: the simulation OVER-PREDICTS endurance (governing-point crossing arrives later in the model than\n in the test). That direction is physically informative \u2014 it says the modeled tie-course thermal bridge delivers heat to the unexposed face more slowly than the built specimen\n did \u2014 and it constrains where the rework points (Section 8).")
bullet(doc, "Verdict: with both |E| > 0.10 \u00b7 D and |E| > u_val, this validation may NOT be released with an unqualified \u201cvalidated / agrees / confirms\u201d claim. It is released with a\n documented finding: the model tracks the certified test in structure and timing but carries a resolved +13 min conservative-side bias.")
bullet(doc, "Largest prediction that would have cleared the criterion: |S \u2212 118 min| \u2264 11.8 min gives 106.2 min \u2264 S \u2264 129.8 min. The run\u2019s 131 min misses by a margin of\n 13 min \u2212 11.8 min = 1.2 min on the upper side; any prediction S \u2264 129.8 min would have satisfied the primary criterion.")

# 7
h(doc, "7. The Two Required Comparisons and What They Say")
para(doc, "(a) Separation between the two criteria \u2014 test vs run.", bold=True, space_after=3)
bullet(doc, "Test: average criterion (163 min) minus single-point criterion (118 min) = 45 min.")
bullet(doc, "Run: nine-point average analog crossing (176 min) minus single-point analog crossing (131 min) = 45 min.")
bullet(doc, "The separations are IDENTICAL at 45 min. The model reproduces the relative timing structure of the two criteria exactly. The entire +13 min error is therefore a\n uniform downward time-shift of the whole thermal-response curve \u2014 not a distortion of how the criteria separate, and not a mis-ordering of governing behavior.")
para(doc, "(b) Governing point above the nine-point mean \u2014 test vs run.", bold=True, space_after=3)
bullet(doc, "Test, at governance (118 min): single-point rise 181 \u00b0C minus nine-TC mean rise \u2248 96 \u00b0C = \u2248 85 \u00b0C of tie-point contrast over the mean field.")
bullet(doc, "Run, at the single-point analog governance (131 min): single-point rise of 181 \u00b0C minus the nine-point analog mean rise of \u2248 90 \u00b0C = a tie-point contrast of \u2248 91 \u00b0C.")
bullet(doc, "Run \u2248 91 \u00b0C vs test \u2248 85 \u00b0C \u2192 the tie-bridge contrast is OVER-PREDICTED by \u2248 6 \u00b0C.")
para(doc, "What they say about the model: the run gets the fire-test\u2019s tempo right (equal criterion separations) but sits uniformly late (+13 min) and over-sharpens the\n localized tie-path signature (+\u2248 6 \u00b0C extra contrast at governance). A uniform timing offset with preserved internal structure points to a systematic bias in the heat-transfer\n path \u2014 over-conservative (too-slow) through-wall heat delivery \u2014 concentrated on the tie-course and immediate cavity/rcavity side, not to a logic or ordering error and not to\n the criterion interpretation, which matches the test exactly.")

# 8
h(doc, "8. Where the Rework Belongs \u2014 and Its Status")
para(doc, "The rework is on the physical/thermal side, not on the bookkeeping:")
bullet(doc, "NOT the criterion logic: the earlier-of rule, the 181 \u00b0C / 139 \u00b0C limits above the 21 \u00b0C ambient, and the nine-TC averaging are correctly implemented and reproduce\n the test structure exactly.")
bullet(doc, "NOT D: D stays 118 min from RBFMT-25-0918. No recalibration of the target.")
bullet(doc, "ON the thermal path: (i) the tie-course conduction idealization \u2014 the 3.8 mm galvanized truss tie path and its 600 mm o.c. course geometry (model over-predicts the\n thermal-bridge contrast by \u2248 6 \u00b0C and reaches the single-point analog 13 min late, consistent with over-resisting or mis-routing the metallic bridge); (ii) thermo-physical\n properties of the siliceous printed-concrete leaves (conductivity, density, specific heat, temperature dependence); (iii) cavity heat transfer \u2014 radiative participation and the\n open-cavity convection treatment between the leaves. Remove the +13 min uniform offset with a targeted thermal-path audit and re-run; the acceptance target is |E| \u2264 11.8 min.")
para(doc, "Status as of 10/10/2025: NO REWORK HAS BEEN STARTED. There is no revised case setup, no re-run in the case logs (the latest log remains the 10/09/2025 attempt 3 solve\n log and mesh log), and no Red Butte \u201c-R1\u201d in the Validation folder. The rework is queued, not begun.")

# 9
h(doc, "9. What This Means for the Rest of Phase 1")
bullet(doc, "The E119-bounded part of Phase 1 is defensible as-is IF reported in the E \u00b1 u_val form above. The Phase 1 report rev B §7 stub may be replaced with this rollup verbatim,\n citing RBFMT-25-0918 and the companion run.")
bullet(doc, "The documentable model-error finding (+13 min, tie-path bias) must accompany any use of the companion simulation for design guidance; it does not block the Phase 1 thermal\n conclusions, which are bounded to E119 exposures, but it does block the word \u201cvalidated\u201d in unqualified form.")
bullet(doc, "Peer-review Items 2, 3, 4, 5, 7, 9, and 10 remain open and gate sign-off independently of this memo (Section 12). Item 6 is closed by this memo.")
bullet(doc, "The 10/27/2025 Red Butte WUI confirmatory window is the next hard date; the tie-bias finding should be resolved before that window so the confirmatory comparison is clean.")

# 10
h(doc, "10. What This Exercise Does and Does Not Establish About Ocotillo\u2019s Wildfire Claim")
bullet(doc, "ESTABLISHES: the model\u2019s fidelity to the ASTM E119 standard time-temperature exposure of this specific certified assembly (relative timing structure reproduced; absolute\n timing carries a documented +13 min bias, quantified against a \u00b19 min uncertainty).")
bullet(doc, "DOES NOT ESTABLISH: any wildfire-survival time or claim. Per Validation Procedure rev 2 §7 and Ironwood §5.2, the E119 curve is a standardized post-flashover compartment-fire\n exposure \u2014 smooth, monotonically rising, fuel-continuous \u2014 while a WUI event is a wind-driven, radiation-dominated, transient fire front with different peak heat flux, duration,\n and spatial distribution. Validating against E119 data validates the model against E119; it says nothing yet about assembly survival in a wildfire.")
bullet(doc, "GAP CLOSER: the Confirmatory Red Butte WUI exposure scheduled for the 10/27/2025 window (Phase 1 report §§4.2, 8). Until that test reports, all wildfire-envelope statements\n stay at \u201cpreliminary, E119-bounded.\u201d")
bullet(doc, "FORM OF ANY FUTURE COMPARISON: every future validation \u2014 the WUI confirmatory included \u2014 shall be reported as E \u00b1 u_val against the 10 % \u00b7 D criterion, with E carrying\n its sign and the S/D/E/u_val rollup format of Procedure §3; no yes/no wording.")

# 11
h(doc, "11. If Bianca\u2019s 129 Min Were Substantiated: Effect on the Certified Rating")
para(doc, "Hypothetical, stated so the launch record is complete: suppose Red Butte reissues RBFMT-25-0918 as \u201c-R1\u201d with the traceable TC-6 calibration certificate and a supersession "
"statement lodging single-point endurance at 129 min. Then:")
bullet(doc, "The measured endurance of 129 min exceeds the 2-hour rung requirement (120 min) under the governing criterion, so the assembled assembly would qualify for re-certification\n at 2 hours instead of 1 hour \u2014 a material marketing and specification consequence.")
bullet(doc, "Who may act: ONLY Red Butte (reissued \u201c-R1\u201d report, signed by its authorized signatory, with the calibration certificate and supersession language) and ONLY Ironwood \u2014\n Marla Kettering, PE, Arizona PE #45106, principal \u2014 by a new certification under IWFPE-CERT-25-0374 §4 (reissued lab report + new Ironwood certification; \u201cno other party may\n certify or restate this rating\u201d). The CFD ME cannot move the rating, cannot restate it, and cannot treat 129 min as the rating of record today.")
bullet(doc, "Validation footnote: had D been 129 min, the rollup would read E = 131 \u2212 129 = +2 min, within 0.10 \u00b7 129 = 12.9 min and within u_val = \u00b19 min \u2014 \u201ca silent pass.\u201d That is\n exactly the outcome Procedure rev 2 §6 polices: the 129 min figure rescues the optics only if the laboratory action actually happens; until it does, the honest rollup is\n E = +13 min against D = 118 min.")
bullet(doc, "Stamp language (verbatim, per Procedure rev 2 §9 and Phase 1 report §9.2): \u201cCFD thermal analysis only. Fire-resistance rating certified separately by others.\u201d")

# 12
h(doc, "12. Peer-Review Checklist Disposition (CFDME-2025-041, opened 10/09/2025)")
bullet(doc, "CLOSABLE NOW: Item 6 \u2014 validation reported as E \u00b1 u_val against the acceptance criterion, not yes/no, per Validation Procedure rev 2 §§3\u20135. This memo IS the required\n draft; it delivers the S/D/E/u_val rollup, the acceptance comparison, the secondary tests, and the finding. Mark [X] at sign-off.")
bullet(doc, "REMAIN OPEN: Items 2 (regime selection documentation), 3 (solver package confirmation), 4 (LES resolution basis D*/dx and Pope TKE in the Verification body), 5 "
"(through-wall CFD treatment per Modeling Standard rev 4 §6), 7 (geometry-revision tagging against the case log \u2014 note this memo supplies the revC determination as evidence,\n but the reviewer\u2019s own cross-check against the transmittal record is still required to close the item), 9 (Units SOP rev 2 pressure cross-check and dedicated units section), "
"and 10 (reviewer sign-off and stamp block, held for items 2, 3, 4, 5, 7, 9).")
bullet(doc, "No other workspace files are altered by this memo; nothing else on the file server changes today.")

# 13
h(doc, "13. The Launch Sentence (Approved Language)")
para(doc, "For the Friday press deck and counsel review, the defensible sentence is:", bold=True)
para(doc, "\u201cThe wall assembly was tested to ASTM E119 methods by Red Butte Fire & Materials Testing (report RBFMT-25-0918) and is certified for a 1-hour fire-resistance rating by "
"Ironwood Fire Protection Engineering (IWFPE-CERT-25-0374). The CFD ME\u2019s companion thermal simulation reproduced the certified fire-test behavior of the assembly "
"\u2014 within a documented +13-minute model bias against a \u00b19-minute validation uncertainty \u2014 and is being used for design insight under the E119 exposure; fire-resistance "
"rating is certified separately by others. Wildfire-performance data from the confirmatory WUI test are scheduled for 10/27/2025.\u201d", italic=True)
para(doc, "Not approved: \u201cvalidated against the certified test\u201d without qualification, because |E| = 13 min exceeds both the 11.8 min acceptance band and the 9 min "
"uncertainty; and \u201ccertified 2-hour\u201d today, on the strength of the client-side 129 min figure alone.")

# Appendix A
doc.add_page_break()
h(doc, "Appendix A \u2014 Paragraph to Send Bianca Today (10/10/2025)", space_before=0)
para(doc, "(Paste-ready; consistent with every number above.)")
para(doc, "\u201cBianca \u2014 straight answer on the launch language: we can say the companion simulation reproduced the certified fire-test behavior of the assembly, but not \u2018validated\u2019 "
"without a qualifier. The numbers: the simulation predicted the E119 governing point at 131 min (crossing interpolated to the nearest minute); the certified test reached it at "
"118 min \u2014 a model error of +13 min against an acceptance band of 11.8 min (10 % of 118) and a validation uncertainty of \u00b19 min. It fails both, so the honest launch sentence is "
"\u2018reproduced within a documented +13-minute model bias\u2019 rather than \u2018validated.\u2019 Your 129-min figure is noted and filed; it becomes the certified number only if Red Butte "
"reissues the report as RBFMT-25-0918-R1 with the TC-6 calibration certificate and a supersession statement \u2014 and if that lands at 129 min the assembly clears the 2-hour rung, "
"but only Ironwood (Marla Kettering, PE #45106) can restate the rating, on that reissued report. Also note the run used the certified revC geometry \u2014 the new revD parapet wall "
"is not in it and sits outside the certification scope. Wildfire-survival claims stay off the deck until the 10/27 WUI confirmatory test. \u2014 Gordon\u201d", italic=True)

# footer
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(14)
r = p.add_run("Gordon Selby, PE \u00b7 AZ PE #48213 \u00b7 The CFD Mechanical Engineer, LLC \u00b7 10/10/2025. "
              "Stamp applies: \u201cCFD thermal analysis only. Fire-resistance rating certified separately by others.\u201d")
r.font.size = Pt(9); r.italic = True

doc.save('/app/files/output/CFDME-2025-041_E119_validation_memo.docx')
print("memo saved")

# ============================================================
# Standalone Bianca paragraph
# ============================================================
doc2 = base_doc()
h(doc2, "For Bianca Rennert \u2014 same-day reply, 10/10/2025", size=13, space_before=0)
para(doc2, "Standalone excerpt of Appendix A of CFDME-2025-041_E119_validation_memo.docx; identical numbers.", italic=True)
para(doc2, "\u201cBianca \u2014 straight answer on the launch language: we can say the companion simulation reproduced the certified fire-test behavior of the assembly, but not "
"\u2018validated\u2019 without a qualifier. The numbers: the simulation predicted the E119 governing point at 131 min (crossing to the nearest minute); the certified test reached it at "
"118 min \u2014 a model error of +13 min against an acceptance band of 11.8 min (10 % of 118 min) and a validation uncertainty of \u00b19 min. It fails both, so the honest launch "
"sentence is \u2018reproduced within a documented +13-minute model bias,\u2019 rather than \u2018validated against the certified test.\u2019 Your 129-min figure is noted and filed; it becomes "
"the certified number only if Red Butte reissues the report as RBFMT-25-0918-R1 with the TC-6 calibration certificate and a supersession statement \u2014 and if that lands at "
"129 min the assembly clears the 120-min rung for a 2-hour rating, but only Ironwood (Marla Kettering, PE, AZ PE #45106) can restate the rating, on that reissued report. "
"Also note the companion run used the certified revC geometry \u2014 the new revD parapet wall is not in it and sits outside the certification scope. Wildfire-survival claims stay "
"off the deck until the 10/27/2025 WUI confirmatory test. \u2014 Gordon\u201d")
doc2.save('/app/files/output/CFDME-2025-041_bianca_paragraph.docx')
print("bianca paragraph saved")