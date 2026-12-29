"""PLE Route C Agent Harness entrypoint.

Supports phased rollout via `submission.yaml` env vars:
- Phase 0 (`HARNESS_MODE=baseline`, `ENABLE_VISION=0`, `ENABLE_L2_GATE=0`):
  Clean single-loop baseline on `google-cloud/gemini-4-neon` (`xhigh`).
- Phase 1 (`HARNESS_MODE=baseline`, `ENABLE_VISION=1`, `ENABLE_L2_GATE=1`):
  Adds native multimodal drawing inspection + deterministic L2 deliverable gate.
- Phase 2 (`HARNESS_MODE=route_c`, `ENABLE_VISION=1`, `ENABLE_L2_GATE=1`,
  `ENABLE_L3_VERIFIER=1`):
  Full 5-stage engineering pipeline:
    Stage 0: Planner (read-only) -> Atomic Engineering Contract
    Stage 1-2: Worker -> Multimodal Extraction + Code-First Solve & Optimize
    Stage 3: Deterministic L2 Deliverable Gate
    Stage 4: Independent Fresh-Context L3 Verifier -> PASS or Defect Fix Loop
"""

from __future__ import annotations

import os
import re

import harness_core
import l2_gate
import prompts
import taskbridge


def _flag(name: str, default: bool = False) -> bool:
  raw = os.environ.get(name)
  if raw is None:
    return default
  return raw.strip().lower() in ("1", "true", "yes", "on")


def _is_pass(verdict: str) -> bool:
  cleaned = re.sub(r"[`*_.\s!]+", "", verdict.strip()).upper()
  return cleaned == "PASS"


async def solve(session: taskbridge.Session) -> str:
  mode = os.environ.get("HARNESS_MODE", "baseline").strip().lower()
  enable_vision = _flag("ENABLE_VISION", default=(mode == "route_c"))
  enable_l2 = _flag("ENABLE_L2_GATE", default=(mode == "route_c"))
  enable_l3 = _flag("ENABLE_L3_VERIFIER", default=(mode == "route_c"))
  max_fix_rounds = int(os.environ.get("MAX_FIX_ROUNDS", "3"))
  planner_max_turns = int(os.environ.get("PLANNER_MAX_TURNS", "15"))
  worker_max_turns = int(os.environ.get("WORKER_MAX_TURNS", "45"))
  verifier_max_turns = int(os.environ.get("VERIFIER_MAX_TURNS", "20"))
  fix_max_turns = int(os.environ.get("FIX_MAX_TURNS", "25"))

  await session.log(
      f"Starting PLE harness: mode={mode} model={harness_core.MODEL} "
      f"effort={harness_core.EFFORT} vision={enable_vision} "
      f"l2={enable_l2} l3={enable_l3}"
  )

  if enable_l2:
    await l2_gate.mark_session_start(session)

  mcp_pool = harness_core.MCPPool(session)
  await mcp_pool.connect()

  vision_note = prompts.VISION_TOOLS_NOTE if enable_vision else ""
  total_left = session.time_left()
  total_minutes = int(total_left / 60) if total_left else "unlimited"

  # ---------------------------------------------------------------------------
  # Phase 0 / Phase 1: Baseline (with optional Vision + L2 Gate)
  # ---------------------------------------------------------------------------
  if mode != "route_c":
    worker = harness_core.RoleAgent(
        session,
        mcp_pool,
        role_name="worker",
        system_prompt=prompts.BASELINE_SYSTEM.format(
            workdir=session.workdir,
            vision_tools=vision_note,
            mcp=mcp_pool.prompt_note,
            minutes=total_minutes,
        ),
        read_only=False,
        enable_vision=enable_vision,
        enable_l2_gate=enable_l2,
        update_final_message=True,
    )
    return await worker.run_turn(session.instruction)

  # ---------------------------------------------------------------------------
  # Phase 2: Full Route C 5-Stage Engineering Pipeline
  # ---------------------------------------------------------------------------
  # Time budget allocation:
  # - Stage 0 (Planner): up to 12% of task time (capped at 1500s / 25m)
  # - Stage 1-3 (Worker + L2): reserves 25% of task time for L3 audit + fixes
  # - Stage 4 (L3 Verifier + Fix loop): uses remaining time down to finish margin
  plan_reserve = None
  check_reserve = None
  if total_left is not None and total_left > 600:
    plan_budget = min(1500.0, total_left * 0.12)
    plan_reserve = max(180.0, total_left - plan_budget)
    check_reserve = max(180.0, total_left * 0.25)

  # Stage 0: Planner (fresh read-only context)
  contract = ""
  if total_left is None or total_left > 600:
    await session.log("=== Stage 0: Planner (Recon & Contract Extraction) ===")
    planner = harness_core.RoleAgent(
        session,
        mcp_pool,
        role_name="planner",
        system_prompt=prompts.PLANNER_SYSTEM.format(
            workdir=session.workdir,
            vision_tools=vision_note,
            mcp=mcp_pool.prompt_note,
        ),
        read_only=True,
        enable_vision=enable_vision,
        enable_l2_gate=False,
        update_final_message=False,
    )
    contract = await planner.run_turn(
        f"Inspect the workspace and produce the Atomic Engineering Contract for"
        f" this task:\n\n{session.instruction}",
        reserve_sec=plan_reserve,
        max_turns=planner_max_turns,
    )
    await session.log(f"Stage 0 Contract length: {len(contract)} chars")

  # Stage 1-3: Worker (Multimodal Extraction + Code-First Solve & Optimize + L2)
  await session.log("=== Stage 1-3: Worker (Solve, Optimize & L2 Gate) ===")
  worker_left = session.time_left()
  worker_minutes = (
      int((worker_left - (check_reserve or 0)) / 60)
      if worker_left is not None
      else "unlimited"
  )
  worker = harness_core.RoleAgent(
      session,
      mcp_pool,
      role_name="worker",
      system_prompt=prompts.WORKER_SYSTEM.format(
          workdir=session.workdir,
          vision_tools=vision_note,
          mcp=mcp_pool.prompt_note,
          minutes=worker_minutes,
      ),
      read_only=False,
      enable_vision=enable_vision,
      enable_l2_gate=enable_l2,
      update_final_message=True,
  )
  worker_prompt = session.instruction
  if contract:
    worker_prompt += (
        "\n\n---\n## Stage 0 Atomic Engineering Contract\n" + contract
    )
  summary = await worker.run_turn(
      worker_prompt,
      reserve_sec=check_reserve,
      max_turns=worker_max_turns,
      checkpoint_turn=max(10, worker_max_turns // 2),
  )

  if not enable_l3:
    return summary

  # Stage 4: Independent Fresh-Context L3 Adversarial Verifier + Fix Loop
  for round_idx in range(1, max_fix_rounds + 1):
    rem = session.time_left()
    if rem is not None and rem < 360:
      await session.log(
          f"Skipping L3 audit round {round_idx}: only {int(rem)}s left"
      )
      break

    await session.log(
        f"=== Stage 4: Independent L3 Audit (Round {round_idx}/{max_fix_rounds}) ==="
    )
    # Run fresh L2 gate snapshot for the verifier
    l2_report = worker.last_l2_report
    if enable_l2:
      _, l2_report = await l2_gate.run_l2_gate(session)

    verifier_reserve = (
        None if rem is None else max(180.0, rem * 0.45)
    )
    verifier = harness_core.RoleAgent(
        session,
        mcp_pool,
        role_name=f"verifier-{round_idx}",
        system_prompt=prompts.VERIFIER_SYSTEM.format(
            workdir=session.workdir,
            vision_tools=vision_note,
            mcp=mcp_pool.prompt_note,
        ),
        read_only=True,
        enable_vision=enable_vision,
        enable_l2_gate=False,
        update_final_message=False,
    )
    audit_prompt = (
        f"## Original Task\n{session.instruction}\n\n"
        f"## Stage 0 Atomic Engineering Contract\n{contract or '(none)'}\n\n"
        f"## Deterministic L2 Gate Report\n{l2_report or '(not run)'}\n\n"
        f"## Worker's Delivery Summary\n{summary}\n\n"
        "Inspect the actual files in the container and independently recompute"
        " governing numbers. Reply `PASS` only if zero material defects remain;"
        " otherwise return a numbered defect list."
    )
    verdict = await verifier.run_turn(
        audit_prompt,
        reserve_sec=verifier_reserve,
        max_turns=verifier_max_turns,
    )
    await session.log(f"L3 Audit Round {round_idx} verdict: {verdict[:400]}")

    if _is_pass(verdict):
      await session.log("L3 Audit PASSED. Finishing task.")
      break

    rem_after = session.time_left()
    if rem_after is not None and rem_after < 240:
      await session.log("Insufficient time for fix round; returning summary.")
      break

    await session.log(f"=== Fix Round {round_idx} (Worker) ===")
    fix_reserve = (
        None
        if rem_after is None
        else max(180.0, rem_after * (0.25 if round_idx < max_fix_rounds else 0.1))
    )
    summary = await worker.run_turn(
        f"An independent Engineer-of-Record auditor reviewed your deliverables"
        f" (Round {round_idx}) and found the following defects:\n\n"
        f"{verdict}\n\n"
        "Fix EVERY valid defect, re-run your verification checks, ensure all"
        " deliverables are updated at their exact paths, and provide an updated"
        " final summary.",
        reserve_sec=fix_reserve,
        max_turns=fix_max_turns,
    )

  return summary


if __name__ == "__main__":
  taskbridge.run(solve)
