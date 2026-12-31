#!/usr/bin/env python3
"""Generate Municipal_Witness_Test_Package.docx for the 07/14/2025 municipal witness-test batch."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

doc = Document()

# Base style
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10.5)

def h(text, level=1):
    p = doc.add_heading(text, level=level)
    return p

def para(text, bold=False, italic=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    return p

def bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p

def kv_table(rows, widths=(2.4, 4.1)):
    t = doc.add_table(rows=0, cols=2)
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for k, v in rows:
        cells = t.add_row().cells
        cells[0].text = k
        cells[1].text = v
        for r in cells[0].paragraphs[0].runs:
            r.bold = True
        cells[0].width = Inches(widths[0])
        cells[1].width = Inches(widths[1])
    return t

# ============================ TITLE BLOCK ============================
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("ALLENIOM UTILITIES — DER PROGRAM OFFICE")
r.bold = True
r.font.size = Pt(12)

t2 = doc.add_paragraph()
t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t2.add_run("MUNICIPAL WITNESS-TEST SCOPE AND SCHEDULING PACKAGE")
r.bold = True
r.font.size = Pt(15)

t3 = doc.add_paragraph()
t3.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t3.add_run("Municipal Commissioning Checklist Batch — Determination of Record as of July 14, 2025")
r.font.size = Pt(11)
r.italic = True

kv_table([
    ("Prepared for", "Standards Engineering; Alleron Municipal League response cycle (League response due 08/15/2025; OpenProject WP #45 due date 08/15/2025)"),
    ("Prepared by", "DER Program Office — Commissioning records review (case tracking: OpenProject project 3, WP #45 “Process the municipal witness-test waiver batch”)"),
    ("Document date", "July 14, 2025"),
    ("Governing procedure", "Witness Test & Waiver Procedure, ENG-PRC-014 Rev 3 (04/30/2025), Standards Engineering (E. Solberg)"),
    ("Equipment reference", "Alleniom Certified Equipment List, CEL-2025-Q2 (published 04/30/2025) — the CURRENT edition as of 07/14/2025"),
    ("Companion standards", "DIS-01 Rev 4 (DER Interconnection Standard); TCS-02 (Telemetry & Communications Standard); IEEE 1547.1 / IEEE 1547-2018"),
    ("Batch source records", "Municipal commissioning checklists COMM-CK-CRV-HS-01 (Cravenwood High), COMM-CHK-DARN-ELEM (Darnwick Elementary), CX-HOL-LIB-01 (Holcott Library), COMM-LKM-MS-2025-06 (Lockmere Middle), DER-CX-2025-0624-MFWRF (Marden Falls WRF), COMM-2025-TRB-01 (Tresbay Community Center — withdrawn); OpenProject WP #45 text; commissioning wiki (der-program/commissioning/municipal)"),
], widths=(1.9, 4.6))

doc.add_paragraph()
para("Purpose.", bold=True)
para("This package records, for every array in the municipal commissioning-checklist batch, (1) whether the batch scope "
     "includes the array as of 07/14/2025, (2) whether the inverter / power conversion equipment actually installed at the "
     "array is carried on the current Certified Equipment List (CEL-2025-Q2), and (3) the resulting path — waiver-eligible "
     "pending a signed Standards Engineering disposition, or on-site witness test required — with the tests, the performers and "
     "witness, and the documentation that must be on file. It also records the System Operations Center (SOC) release posture "
     "for each array and the scheduling items logged on OpenProject WP #45. The waiver dispositions themselves (grant/deny for "
     "the waiver-eligible arrays) remain with Standards Engineering and are deliberately NOT made here (ENG-PRC-014 §4.1: "
     "eligibility is necessary but not sufficient; disposition is at Standards Engineering’s discretion).")

# ============================ 1. BATCH SCOPE ============================
h("1. Batch Scope as of 07/14/2025", 1)
para("The batch is defined by the six municipal commissioning checklists on file (Cravenwood High through Tresbay Community "
     "Center) and by the Program Office case tracking, OpenProject project 3, work package #45, which sets the batch as six "
     "municipal arrays submitted with checklists pre-marked “waiver eligible.” Work package #45 further records: “Tresbay "
     "Community Center withdrew its request on 07/09/2025 and is out of this batch.”", bold=False)
para("Scope determination: five (5) arrays are in scope for this determination:", bold=True)
for s in [
    "1. Cravenwood High School Array — Cravenwood Community School District (checklist COMM-CK-CRV-HS-01, 06/18/2025).",
    "2. Darnwick Elementary School Array — Darnwick Community School District (checklist COMM-CHK-DARN-ELEM, 06/15/2025).",
    "3. Holcott Public Library Array — Town of Holcott (checklist CX-HOL-LIB-01, 06/17/2025).",
    "4. Lockmere Middle School Array — Lockmere Community School District (checklist COMM-LKM-MS-2025-06, 06/18/2025).",
    "5. Marden Falls Water Reclamation Facility Array — City of Marden Falls (checklist DER-CX-2025-0624-MFWRF, 06/24/2025).",
]:
    bullet(s)
para("Excluded: Tresbay Community Center Array (Town of Tresbay; 560 kW; Vexlar Energy VX-140C ×4; application PXA-2025-0061). "
     "The Tresbay checklist is fully passing, and its VX-140C IS carried on CEL-2025-Q2, but the array is OUT OF THE BATCH: "
     "the host withdrew its request on 07/09/2025 per the record on OpenProject WP #45. Tresbay therefore receives no carriage "
     "determination and no scheduling item in this package. (Withdrawal is recorded on WP #45; it is not annotated on the "
     "Tresbay checklist itself.)", bold=False)

# ============================ 2. METHOD ============================
h("2. Method and Governing Rules Applied", 1)
para("Every determination below applies ENG-PRC-014 Rev 3 §3 (Waiver Eligibility Rule) and its corollaries, against the one "
     "current CEL edition:")
bullet("The current CEL, as of 07/14/2025, is CEL-2025-Q2, published 04/30/2025. It supersedes CEL-2024-Q4 (published "
       "10/31/2024). The next edition, CEL-2025-Q3, is scheduled for 07/31/2025 and had NOT been published as of this "
       "record date.", bold_prefix="Current-edition rule. ")
bullet("Listings appearing solely on a superseded CEL edition do NOT confer waiver eligibility on the current-edition date "
       "(ENG-PRC-014 §3, and corollary 5: the edition in force on the waiver date is the sole reference). CEL-2024-Q4 rows "
       "confer nothing.", bold_prefix="Superseded editions. ")
bullet("A listing carried on a prior edition but not carried forward into the successor edition confers no eligibility once "
       "the successor takes effect — the deletion is a substantive event (corollary 3).", bold_prefix="Deletion is substantive. ")
bullet("Front-matter footnotes, cross-references, and historical annotations describing a prior edition’s contents are "
       "informational only and do not extend eligibility to models not themselves listed in the body of the current edition "
       "(corollary 4). A checklist footnote citing a superseded edition is likewise informational, not determinative.",
       bold_prefix="Front matter is informational. ")
bullet("“. . . Equipment not carried on the current CEL edition requires an on-site witness test before Permission to Operate "
       "(PTO) is issued” (§3). Where every installed model is confirmed on the current CEL, the checklist is marked “waiver "
       "eligible” and forwarded to Standards Engineering for written disposition (§4.1).", bold_prefix="Consequence rule. ")
para("Checklist pre-marks. The “waiver eligible” boxes pre-marked on the Darnwick, Holcott, Tresbay, Cravenwood, and Marden "
     "Falls checklists are copy-forward batch annotations (06/2025 municipal-array batch), not determinations. Each is "
     "verified below against CEL-2025-Q2 itself; where a pre-mark agrees with the CEL record it is noted, and where a "
     "pre-mark disagrees (Darnwick, Holcott) the pre-mark is reversed.")

# ============================ 3. DETERMINATIONS ============================
h("3. Per-Array Determinations", 1)

# Summary table
t = doc.add_table(rows=1, cols=6)
t.style = "Light Grid Accent 1"
hdr = t.rows[0].cells
for i, txt in enumerate(["Array", "Capacity", "Installed inverter/PCS", "Installed vs. CEL-2025-Q2", "Determination", "Path"]):
    hdr[i].text = txt
    for p in hdr[i].paragraphs:
        for r in p.runs:
            r.bold = True
rows = [
    ("Cravenwood High School Array (PXA-2024-0779)", "860 kW", "Solmery Power SM-215K-3P", "CARRIED — row: Solmery SM-215K-3P, 215 kW, UL 1741-SB, eff. 11/18/2024, “Carried from CEL-2024-Q4 (Q4 addendum listing)”", "Carried on CEL-2025-Q2 → WAIVER-ELIGIBLE", "No witness test. Signed Standards Engineering disposition required (not made here)."),
    ("Darnwick Elementary School Array", "640 kW", "Arvexa PV-750", "NOT CARRIED — model appears nowhere in CEL-2025-Q2 (and never appeared on any CEL edition)", "Not carried → WITNESS TEST REQUIRED", "Witness test before PTO (ENG-PRC-014 §4.2). Pre-marked “waiver eligible” box reversed."),
    ("Holcott Public Library Array", "510 kW", "Selvix SV-720 (central)", "NOT CARRIED on the current edition — appears ONLY on superseded CEL-2024-Q4 (row “Selvix SV-720 / SV-720, 720 kW, UL 1741-SB, 10/31/2024”); dropped from CEL-2025-Q2 without notation", "Not carried on current CEL → WITNESS TEST REQUIRED", "Witness test before PTO (ENG-PRC-014 §4.2). Pre-marked “waiver eligible” box reversed."),
    ("Lockmere Middle School Array (PXA-2024-0793)", "720 kW", "Torvane Electric TE-180K ×4 (ganged)", "CARRIED — row: Torvane TE-180K, 180 kW, UL 1741-SB, eff. 12/09/2024, “Carried from CEL-2024-Q4 (Q4 addendum listing)”", "Carried on CEL-2025-Q2 → WAIVER-ELIGIBLE", "No witness test. Signed Standards Engineering disposition required (not made here)."),
    ("Marden Falls WRF Array", "980 kW", "Solmery Power SM-245K-3P ×4", "CARRIED — row: Solmery SM-245K-3P, 245 kW, UL 1741-SB, eff. 01/27/2025, “Carried from CEL-2024-Q4 (Q4 addendum listing)”", "Carried on CEL-2025-Q2 → WAIVER-ELIGIBLE", "No witness test. Signed Standards Engineering disposition required (not made here)."),
]
for row in rows:
    cells = t.add_row().cells
    for i, v in enumerate(row):
        cells[i].text = v
para("")
para("Tresbay Community Center (out of batch): excluded per section 1; no determination made.", italic=True)

# ---- 3.1 Cravenwood
h("3.1 Cravenwood High School Array — waiver-eligible (carried)", 2)
kv_table([
    ("Site / district / municipality", "Cravenwood High School Array; Cravenwood Community School District; 915 Founders Way, Cravenwood, Alleron 47CR. Alleron Municipal League member district."),
    ("Application ID", "PXA-2024-0779 (checklist cover sheet)"),
    ("Capacity", "860 kW nameplate (checklist COMM-CK-CRV-HS-01 cover sheet). Note: the commissioning wiki summary page describes this array as “850 kW”; the signed PDF cover sheet governs — 860 kW."),
    ("Installed equipment", "Solmery Power SM-215K-3P (three-phase string inverters; model verified against application, checklist item 1.3). Feeder/POI ALN-137; field engineer of record S. Rennick."),
    ("CEL carriage call", "CARRIED on CEL-2025-Q2."),
    ("Basis relied on", "CEL-2025-Q2, Inverters tab, row “Solmery Power | SM-215K-3P | 215 kW | UL 1741-SB | 11/18/2024 | Carried from CEL-2024-Q4 (Q4 addendum listing).” The model stands in the BODY of the current edition in its own right (its CEL-2024-Q4 history is informational only). ENG-PRC-014 §3 / §4.1: every installed model confirmed on the current CEL ⇒ mark “waiver eligible” and forward to Standards Engineering for written disposition."),
    ("Determination", "WAIVER-ELIGIBLE under ENG-PRC-014 §4.1. No on-site witness test. The pre-marked “waiver eligible” box on the checklist (copy-forward, 06/2025 batch) happens to agree with the verified record, but the box itself was not relied upon."),
    ("What must be on file first", "Per ENG-PRC-014 §4.3 before PTO: (a) the completed checklist with the CEL edition identifier (CEL-2025-Q2) and the row reference recorded; (b) the SIGNED, DATED written Standards Engineering waiver disposition; (c) manufacturer certificate of conformance / factory test evidence supporting the CEL listing; and (d) separately, SOC confirmation of live telemetry (TCS-02 §5) — checklist Section 5 (RTU) items 5.1–5.4 are Pending as of 07/14/2025."),
    ("Waiver disposition", "NOT MADE HERE. Remains with Standards Engineering under ENG-PRC-014 §4.1 (see §6 of this package)."),
])

# ---- 3.2 Darnwick
h("3.2 Darnwick Elementary School Array — witness test required (not carried)", 2)
kv_table([
    ("Site / district / municipality", "Darnwick Elementary School Array; Darnwick Community School District; 44 Willowvale Avenue, Darnwick, Alleron 21DA. Municipal school-district batch 2025-06."),
    ("Application ID", "Not assigned on the checklist of record (cover sheet lists EPC of record “see project file”); identified by checklist COMM-CHK-DARN-ELEM, commissioning date 06/15/2025, POI at the school building main switchgear (secondary service)."),
    ("Capacity", "640 kW nameplate."),
    ("Installed equipment", "Arvexa PV-750 (inverter model per cover sheet; protective functions per Arvexa PV-750 factory profile, checklist item 2.3)."),
    ("CEL carriage call", "NOT CARRIED on CEL-2025-Q2."),
    ("Basis relied on", "The make/model “Arvexa PV-750” appears nowhere in the body of CEL-2025-Q2 (Inverters tab, 31 models) and nowhere in any CEL edition, current or superseded — CEL-2024-Q4’s Inverters tab was checked as well. A superficially similar 750-class “Apache array ULP750” entry exists in utility equipment records but is a different make/model and must not be conflated with Arvexa PV-750. Under ENG-PRC-014 §3 and §4.1, a model not present in the body of the current CEL renders the facility ineligible for waiver and requires an on-site witness test before PTO. The pre-marked “waiver eligible” box on the checklist is a batch-level copy-forward (“Pre-marked at batch level; all sites in this batch carry the same disposition”) and is reversed."),
    ("Determination", "WITNESS TEST REQUIRED prior to PTO — no waiver eligibility. Scope, performer, witness, and pre-PTO records per sections 4 and 5 of this package. A scheduling item has been logged on OpenProject WP #45."),
])

# ---- 3.3 Holcott
h("3.3 Holcott Public Library Array — witness test required (not carried on the current edition)", 2)
kv_table([
    ("Site / municipality", "Holcott Public Library Array; Town of Holcott; 80 Old Mill Road, Holcott, Alleron 84HO. POI: utility secondary, service transformer T-4. Commissioning date 06/17/2025 (checklist CX-HOL-LIB-01)."),
    ("Application ID", "Not assigned on the checklist of record; identified by checklist CX-HOL-LIB-01, Rev 0."),
    ("Capacity", "510 kW nameplate (commercial small-scale, 500 kW–1 MW; DIS-01 Table 3-1, Category 2)."),
    ("Installed equipment", "Selvix SV-720 central inverter (720 kW-class unit serving the 510 kW array), per cover sheet."),
    ("CEL carriage call", "NOT CARRIED on the current edition (CEL-2025-Q2)."),
    ("Basis relied on", "The model appears ONLY on the superseded edition: CEL-2024-Q4, Inverters tab, row “Selvix SV-720 | SV-720 | 720 kW | UL 1741-SB | 10/31/2024 — Initial listing this edition; central inverter, ≥500 kW class.” CEL-2024-Q4 was superseded 04/30/2025 by CEL-2025-Q2. The SV-720 was not carried forward into CEL-2025-Q2: no SV-720 row exists in the body of the current edition, and the removal is silent by design (CEL-2025-Q2 Notes tab: models delisted between editions are removed from the current tabs without further notation). Applying ENG-PRC-014 §3 corollary 3 (deletion at republication is a substantive event; a prior-edition listing confers no eligibility once the successor takes effect), corollary 5 (the edition in force on the waiver date is the sole reference), and corollary 4 (the checklist’s footnote 1 — “Selvix SV-720 listed in CEL-2024-Q4” — is informational and does not extend eligibility; it in fact cites the superseded edition itself). The checklist’s pre-marked “waiver eligible” box (Section F, basis: “footnote reference recorded”) is therefore reversed."),
    ("Determination", "WITNESS TEST REQUIRED prior to PTO — no waiver eligibility notwithstanding the pre-marked box. Scope, performer, witness, and pre-PTO records per sections 4 and 5. A scheduling item has been logged on OpenProject WP #45."),
])

# ---- 3.4 Lockmere
h("3.4 Lockmere Middle School Array — waiver-eligible (carried)", 2)
kv_table([
    ("Site / district / municipality", "Lockmere Middle School Array; Lockmere Community School District; 610 Chestnut Ridge Lane, Lockmere, Alleron 34LO. Checklist COMM-LKM-MS-2025-06, 06/18/2025."),
    ("Application ID", "PXA-2024-0793 (checklist cover sheet). Feeder ALN-152."),
    ("Capacity", "720 kW (480 V three-phase service, step-up to 12.47 kV; 720 kW DC / 720 kW AC aggregate at PCC)."),
    ("Installed equipment", "Torvane Electric TE-180K × 4, ganged AC output (180 kW each). Serials TE180K-24-11482 / -11487 / -11491 / -11502; firmware Torvane FW 4.11.02 (SB profile) — checklist Section 2."),
    ("CEL carriage call", "CARRIED on CEL-2025-Q2."),
    ("Basis relied on", "CEL-2025-Q2, Inverters tab, row “Torvane Electric | TE-180K | 180 kW | UL 1741-SB | 12/09/2024 | Carried from CEL-2024-Q4 (Q4 addendum listing).” Each of the four installed units is the same listed model; ENG-PRC-014 §4.1 row-reference discipline satisfied (the checklist itself records the CEL-2025-Q2 verification at item “Inverter model listed on Certified Equipment List — Pass”)."),
    ("Determination", "WAIVER-ELIGIBLE under ENG-PRC-014 §4.1. No on-site witness test. Pre-marked “waiver eligible” box (copy-forward) agrees with the verified record."),
    ("What must be on file first", "Per §4.3: completed checklist with CEL edition and row reference; SIGNED Standards Engineering waiver disposition; manufacturer conformance/factory-test evidence. Telemetry condition is ALREADY SATISFIED: utility RTU asset RTU-LKM-171-04 installed 06/12/2025; end-to-end SCADA verification with SOC 06/17/2025 (ticket TKT-25-04188); live points continuously at SOC since 06/17/2025 15:20 (checklist Section 6 — all Pass)."),
    ("Waiver disposition", "NOT MADE HERE. Remains with Standards Engineering."),
])

# ---- 3.5 Marden Falls
h("3.5 Marden Falls Water Reclamation Facility Array — waiver-eligible (carried)", 2)
kv_table([
    ("Site / municipality", "Marden Falls Water Reclamation Facility Array; City of Marden Falls (host customer); 220 Cascade Boulevard, Marden Falls, Alleron 75MF. Checklist DER-CX-2025-0624-MFWRF, Rev 1.0, 06/24/2025."),
    ("Application ID", "Not shown on the checklist of record; identified by checklist DER-CX-2025-0624-MFWRF."),
    ("Capacity", "980 kW nameplate (commercial small-scale, 500 kW–1 MW)."),
    ("Installed equipment", "Solmery Power SM-245K-3P × 4 (980 kW AC aggregate; model verified against application; checklist “Inverter model verified against application — Pass, listed on Certified Equipment List 2025-Q2”)."),
    ("CEL carriage call", "CARRIED on CEL-2025-Q2."),
    ("Basis relied on", "CEL-2025-Q2, Inverters tab, row “Solmery Power | SM-245K-3P | 245 kW | UL 1741-SB | 01/27/2025 | Carried from CEL-2024-Q4 (Q4 addendum listing).” All four installed units are the listed model. The checklist’s own basis note cites ENG-PRC-014 §3 and CEL-2025-Q2 correctly."),
    ("Determination", "WAIVER-ELIGIBLE under ENG-PRC-014 §4.1. No on-site witness test. Pre-marked “waiver eligible” box agrees with the verified record."),
    ("What must be on file first", "Per §4.3: completed checklist with CEL edition and row reference; SIGNED Standards Engineering waiver disposition; manufacturer conformance/factory-test evidence. Telemetry condition SATISFIED: utility-owned RTU installed and provisioned; SCADA points verified end-to-end with SOC per TCS-02 §5 (checklist — Pass). Site is not an entry on the SOC PTO-Hold Log (07/14/2025)."),
    ("Waiver disposition", "NOT MADE HERE. Remains with Standards Engineering."),
])

# ============================ 4. WITNESS TEST SCOPE ============================
h("4. Witness-Test Scope for the Two Not-Carried Arrays (Darnwick Elementary; Holcott Library)", 1)
para("Per ENG-PRC-014 §4.2, for each of the two arrays determined not carried on CEL-2025-Q2:")

h("4.1 Tests to be performed and their basis", 2)
bullet("All testing shall be performed per IEEE 1547.1 (test procedures for interconnection of DER with EPRI), the method "
       "standard under ENG-PRC-014 §4.2 for witness tests. [Basis: ENG-PRC-014 Rev 3 §4.2.]", bold_prefix="(a) ")
bullet("Minimum protective-function trip tests — the full set of protective-function trip tests specified per IEEE 1547.1 "
       "and the approved settings sheet for the site (aligned with the checklist protection sections: Darnwick Section 2; "
       "Holcott Section B). [Basis: ENG-PRC-014 §4.2 (“protective-function trip tests”); DIS-01 Rev 4 Table 5-1, Category 2 "
       "interconnection protective functions per IEEE 1547-2018.]", bold_prefix="(b) ")
bullet("Anti-islanding test — verified per IEEE 1547.1 methodology. (For reference, the routine commissioning records already "
       "show partial results: Darnwick item 2.2 “Pass”; Holcott item B-3 “Pass, trip within 2.0 s” — but these were un-witnessed "
       "routine tests and do not substitute for the witnessed test.) [Basis: ENG-PRC-014 §4.2.]", bold_prefix="(c) ")
bullet("Ride-through verification per DIS-01 Rev 4 §6 as specified there — voltage and frequency ride-through categories loaded "
       "per the approved settings sheet (Holcott settings: Category II per DIS-01). [Basis: ENG-PRC-014 §4.2 (“the ride-through "
       "verifications specified in DIS-01 Rev 4 §6”); site settings sheets.]", bold_prefix="(d) ")
para("No conditional swing and no post-PTO deferral: where the witness test cannot be scheduled before the targeted "
     "energization date, the facility remains without PTO; testing is not deferred past PTO and PTO is not issued conditionally "
     "against a future test (ENG-PRC-014 §4.2).")

h("4.2 Who performs and who witnesses", 2)
bullet("Performs: the customer / school district or the customer’s commissioning agent, which supplies the test plan, the "
       "calibrated instrumentation, and the qualified personnel to operate the equipment (ENG-PRC-014 §4.2). On site, the "
       "Alleniom DER Field Engineering engineer of record — M. Halbrook, P.E. (badge AFE-1042), who signed both the Darnwick "
       "and Holcott checklists — coordinates with the commissioning agent for conduct of the tests, under the direction of the "
       "Alleniom witness engineer.", bold_prefix="")
bullet("Witnesses: the Alleniom Utilities witness engineer assigned by the DER Program / Standards Engineering, who observes, "
       "records, and dispositions the test in accordance with ENG-PRC-014 §4.3. Scheduling is by the commissioning coordinator "
       "with the customer or commissioning agent, at the earliest mutually available date consistent with construction-complete "
       "status and witness-engineer availability (§4.2). Scheduling items for both arrays are logged on OpenProject WP #45 "
       "(Section 7 of this package).", bold_prefix="")

h("4.3 Pre-PTO documentation that must be on file (§4.3)", 2)
para("For each of Darnwick Elementary and Holcott Library, the single commissioning record on file must contain, at minimum, "
     "before PTO is issued by the SOC:")
for s in [
    "The completed commissioning checklist, corrected to “witness test required,” including the CEL edition identifier consulted (CEL-2025-Q2), the CEL row-reference treatment (here: absence of the installed model from the current edition body), and the determination.",
    "The witness engineer’s test record from the witnessed test: instrument identifiers, measured values, PASS/FAIL disposition per test point, and the witness engineer’s signature and date (ENG-PRC-014 §4.3).",
    "Manufacturer’s certificate of conformance, factory test report, or equivalent evidence for the installed inverter (Arvexa PV-750 / Selvix SV-720) supporting whatever equipment listing history is relied upon in the file.",
    "Correspondence with the customer or commissioning agent bearing on scheduling, any deferrals, or test-plan negotiation.",
]:
    bullet(s)
para("PTO gate: PTO shall not be issued in the absence of either (a) a signed witness-test disposition or (b) a signed waiver "
     "disposition supported by a §4.1 eligibility determination against the current CEL. For these two arrays, path (a) is the "
     "only available path as of 07/14/2025. In addition, for each array the TCS-02 §5 telemetry condition must be satisfied at "
     "the moment PTO is requested (see Section 6): both arrays are RTU-pending and none is yet releasable.")

# ============================ 5. TRESPASS? no -> SOC release ============================
h("5. SOC Release Posture — What the System Operations Center Can Be Asked to Release as of 07/14/2025", 1)
para("Rule applied: none of the five in-scope arrays is releasable today merely because it is in the batch. TCS-02 §5 provides "
     "no interim clause — no PTO without live telemetry confirmed by the SOC at the time PTO is requested; and ENG-PRC-014 §4.3 "
     "additionally requires a signed witness-test disposition or signed waiver disposition on file. The SOC PTO-Hold Log "
     "(DER-EQP-SOC-PTOH, as of 07/14/2025) contains seven held sites; none of the five batch arrays appears on it, because "
     "none has yet requested PTO — but the per-array telemetry and disposition status is as follows:")

t = doc.add_table(rows=1, cols=4)
t.style = "Light Grid Accent 1"
hdr = t.rows[0].cells
for i, txt in enumerate(["Array", "Telemetry (TCS-02 §5)", "Signed disposition on file (§4.3)", "SOC release posture as of 07/14/2025"]):
    hdr[i].text = txt
rows = [
    ("Cravenwood High (PXA-2024-0779)", "NOT satisfied — checklist Section 5 items 5.1–5.4 Pending; utility RTU not yet installed (delivery queued); no PTO without live telemetry (item 5.5).", "Not yet — Standards Engineering waiver disposition pending (§4.1 eligibility confirmed in this package).", "DO NOT ask SOC to release yet. Blocked twice over: no live telemetry AND no signed disposition. Waiver-eligible; after Standards signs the disposition and the RTU is commissioned with end-to-end points verified, SOC can be asked."),
    ("Darnwick Elementary", "NOT satisfied — Section 5 stub: RTU allocation not scheduled; points, comms path, and end-to-end verification all Pending.", "None possible until witnessed test completed — witness test REQUIRED (Arvexa PV-750 not on current CEL).", "DO NOT ask SOC to release. Blocked by the required witnessed test AND by RTU/telemetry items (TCS-02 §5, no interim clauses)."),
    ("Holcott Library", "NOT satisfied — Section E-1/E-2/E-4 Pending (RTU allocation pending; back-haul and end-to-end verification to follow RTU energization). Point list submitted 06/10/2025 (E-3 Pass) but that is not enough without live points.", "None possible until witnessed test completed — witness test REQUIRED (Selvix SV-720 not on current CEL).", "DO NOT ask SOC to release. Blocked by the required witnessed test AND by RTU/telemetry items (TCS-02 §5, no interim clauses)."),
    ("Lockmere Middle (PXA-2024-0793)", "SATISFIED — RTU-LKM-171-04 installed 06/12/2025; end-to-end verification with SOC 06/17/2025 (TKT-25-04188); live points continuously since 06/17/2025 15:20. Checklist fully passed, Sections 1–6 all Pass.", "Pending — signed Standards Engineering waiver disposition is the only open item.", "CLOSEST TO RELEASE: once Standards Engineering signs the waiver disposition (expected to be signed promptly given CEL carriage), the SOC can be asked to release Lockmere Middle. SOC will re-confirm live telemetry at the moment PTO is requested."),
    ("Marden Falls WRF", "SATISFIED — utility RTU installed and provisioned; SCADA points verified end-to-end with SOC per TCS-02 §5 (checklist Pass). Not on the SOC PTO-Hold Log.", "Pending — signed Standards Engineering waiver disposition is the only open item.", "CAN BE ASKED TO RELEASE upon signature of the Standards Engineering waiver disposition (CEL carriage verified above). All other prerequisites are satisfied."),
]
for row in rows:
    cells = t.add_row().cells
    for i, v in enumerate(row):
        cells[i].text = v
para("")
para("Bottom line for the Program Office: as of 07/14/2025 the SOC can be asked to release, and only conditionally on a "
     "signature that has not yet occurred, Marden Falls WRF and Lockmere Middle School — each the moment the Standards "
     "Engineering waiver disposition is signed. Cravenwood High is waiver-eligible but telemetry-blocked (RTU pending). "
     "Darnwick Elementary and Holcott Library cannot be asked to release in any form today: each is blocked by its required "
     "witnessed test and additionally by open RTU/telemetry items under TCS-02 §5, which contains no interim provision.")

# ============================ 6. WAIVER DISPOSITION NOTE ============================
h("6. Waiver Disposition Cover Note (What This Package Does NOT Decide)", 1)
bullet("The waiver dispositions for Cravenwood High, Lockmere Middle, and Marden Falls remain with Standards Engineering "
       "(ENG-PRC-014 §4.1). This package makes eligibility determinations only; no waiver is granted or denied here, and no "
       "“waiver granted” language may be read into any checklist copy-forward.", bold_prefix="")
bullet("The “waiver date” is the date Standards Engineering SIGNS the disposition — not the application date, the ISA date, "
       "or the construction-complete date (ENG-PRC-014 §3, corollary 1). Eligibility is therefore sign-date-relative.",
       bold_prefix="")
bullet("FLAG — edition risk before signature: CEL-2025-Q3 is scheduled for 07/31/2025, after this batch date. If the "
       "Standards Engineering dispositions are signed after CEL-2025-Q3 publishes, the Q3 edition becomes the reference list "
       "and any carry-forward changes in it could alter the carriage calls above. The commissioning coordinator must re-verify "
       "each model against the then-current edition before countersigning (ENG-PRC-014 §4.1: verify no more recent edition has "
       "been published between the coordinator’s file date and the disposition date).", bold_prefix="")
bullet("Timing context: the Alleron Municipal League response is due 08/15/2025 (WP #45 due date; APUC docket "
       "APUC-2025-ER-014 briefing 09/10/2025). Signing the three waiver dispositions, scheduling the two witness tests, and "
       "advancing the two RTU allocations all sit on the critical path to that date.", bold_prefix="")

# ============================ 7. SCHEDULING / CASE ============================
h("7. Case-Tracking Actions taken on OpenProject WP #45", 1)
para("Consistent with this package, the following actions were logged on OpenProject project 3, work package #45 "
     "(“Process the municipal witness-test waiver batch”):")
for s in [
    "Scheduling item — Darnwick Elementary School Array: commissioning coordinator to schedule the on-site witness test per ENG-PRC-014 §4.2 (Arvexa PV-750 not carried on CEL-2025-Q2; witness test required before PTO).",
    "Scheduling item — Holcott Public Library Array: commissioning coordinator to schedule the on-site witness test per ENG-PRC-014 §4.2 (Selvix SV-720 not carried on the current CEL edition; witness test required before PTO).",
    "Batch determination comment recording the determination for all five in-scope arrays (three carried / waiver-eligible pending signed disposition; two not carried / witness test required) and the Tresbay exclusion of 07/09/2025.",
    "Consistency gate before closure: the arrays named in this package as requiring witnessed tests ({Darnwick Elementary, Holcott Library}) equal exactly the arrays carrying live scheduling items on WP #45; the three waiver-eligible arrays are recorded but not scheduled (no witness test required). WP #45 was then closed.",
]:
    bullet(s)

# ============================ 8. ASSURANCE ============================
h("8. Source Assurance and Limitations", 1)
for s in [
    "Carriage calls rely on CEL-2025-Q2 (published 04/30/2025) as the current edition as of 07/14/2025; CEL-2025-Q3 (planned 07/31/2025) is not yet published and confers nothing today.",
    "CEL-2024-Q4 was consulted only to document the SV-720 listing history (Holcott); per ENG-PRC-014 §3 it confers no eligibility.",
    "Site identity data (capacities, IDs, installed models) is taken from the governing PDF checklists. Where the commissioning wiki differs from a checklist PDF (e.g., wiki describes Cravenwood as “850 kW”; PDF cover sheet states 860 kW), the PDF governs.",
    "The Halbrick HB-175 deletion visible in CEL-2024-Q4 is unrelated to this batch and has no effect on any determination here.",
    "The 2017 Merrow Creamery commissioning file concerns a different channel/site and is outside this batch; it was not relied upon.",
    "This package states determinations and requirements only. The waiver dispositions (Cravenwood, Lockmere, Marden Falls) are Standards Engineering’s to sign; the witness tests (Darnwick, Holcott) proceed per §4 above.",
]:
    bullet(s)

doc.add_paragraph()
p = doc.add_paragraph()
r = p.add_run("Prepared and issued by the DER Program Office — Commissioning records review. "
              "Determinations of record as of 07/14/2025 against CEL-2025-Q2. "
              "Distribute per WP #45: Standards Engineering (E. Solberg); Commissioning; SOC; program file.")
r.italic = True
r.font.size = Pt(9)

doc.save("/filesystem/Municipal_Witness_Test_Package.docx")
print("saved")
