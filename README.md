# ple-route-c — 5-Stage Engineering Agent Harness for PLE

Open-source autonomous agent harness for **Physical-Engineering's Last Exam (PLE)** targeting `google-cloud/gemini-4-neon` (`xhigh` reasoning, 1M context, native multimodal vision).

## Architecture (5-Stage Closed-Loop Engineering Pipeline)
1. **Stage 0 — Planner (`read_only`)**: Inspects all workspace inputs (`.pdf`, `.xlsx`, `.docx`, `.dxf`, `.eml`, `.ifc`) and active MCP applications (`mail`, `openproject`, `wiki`, `nextcloud`, `mysql`, `calendar`) to emit an **Atomic Engineering Contract** (exact deliverable paths, hard safety/feasibility gates $G=1$, optimization objective $O'$, and workspace validators).
2. **Stages 1–2 — Worker (`read_write` + Vision)**: Multimodal drawing inspection (`view_image` + `render_pdf` with high-DPI normalized crop/zoom), code-first computation with unit rigor, template-fidelity enforcement, bounded turn budgets with mid-run checkpoint & 5-turn emergency packaging nudges.
3. **Stage 3 — Deterministic L2 Deliverable Gate (`l2_gate.py`)**: Scans created/modified files (including unpacking `.zip` deliverables), automatically diffs `.xlsx` sheets & headers against workspace `templates/*.xlsx`, detects Excel formula errors (`#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`, `#NUM!`) and uncached formula cells, validates `.py` syntax, `.ifc` STEP framing, `.pdf`/`.docx` headers, and recognizes MCP `.apps_data` state changes.
4. **Stage 4 — Independent Fresh-Context L3 Adversarial Verifier (`read_only`)**: Launches a clean-context Engineer-of-Record auditor that independently recomputes governing numbers and inspects deliverables on disk, replying `PASS` or a numbered defect list routed back to Worker for up to `MAX_FIX_ROUNDS=3` targeted fix rounds.

## Stage 1 Dev Artifacts Provenance
Per official competition FAQ (#771070), the committed `artifacts/` covering **29/29 public dev tasks** (28/29 usable, 26/29 non-zero, mean **0.2091**) were generated and locally judged using a self-hosted open-weight model (`openai-compatible/Qwen4-35B-A3B-Uncensored`), then `submission.yaml` was switched to `google-cloud/gemini-4-neon` for Stage 2 evaluation.

## License
Apache-2.0
