"""Offline unit tests for PLE Route C harness (zero Docker, zero paid API)."""

from __future__ import annotations

import asyncio
import json
import os
import sys
import types
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Allow running offline tests even when the host venv has not installed openai.
if "openai" not in sys.modules:
  try:
    import openai  # noqa: F401
  except ImportError:
    _stub = types.ModuleType("openai")
    class _OpenAIError(Exception):
      pass
    class _APIError(_OpenAIError):
      pass
    class _APIStatusError(_APIError):
      status_code = 400
    _stub.OpenAIError = _OpenAIError
    _stub.APIError = _APIError
    _stub.APIStatusError = _APIStatusError
    _stub.AsyncOpenAI = lambda **kw: None
    sys.modules["openai"] = _stub

import harness_core
import serve


class FakeSession:
  def __init__(self, instruction="Solve task", workdir="/app", time_left=3600.0):
    self.instruction = instruction
    self.workdir = workdir
    self.limits = {"exec_timeout_sec": 600, "agent_timeout_sec": int(time_left)}
    self.mcp_servers = []
    self.final_message = ""
    self._time_left = time_left
    self.logs: list[str] = []
    self.usages: list[tuple] = []
    self.files: dict[str, bytes] = {}
    self.l2_fail_once = False

  def time_left(self):
    return self._time_left

  async def log(self, text: str):
    self.logs.append(text)

  async def usage(self, model, inp, out, cached=0):
    self.usages.append((model, inp, out, cached))

  async def exec(self, command: str, timeout_sec: int = 120):
    if "touch /tmp/_ple_start_marker" in command:
      return {"exit_code": 0, "output": "", "timed_out": False}
    if "L2_AUDIT_SCRIPT" in command or "changed_count" in command:
      if self.l2_fail_once:
        self.l2_fail_once = False
        payload = {
            "changed_count": 1,
            "checked": [{"path": "/app/out.xlsx", "size": 100}],
            "issues": ["XLSX ISSUE /app/out.xlsx: Sheet1!B2 cached error=#REF!"],
        }
      else:
        payload = {
            "changed_count": 1,
            "checked": [{"path": "/app/out.xlsx", "size": 100}],
            "issues": [],
        }
      return {"exit_code": 0, "output": json.dumps(payload), "timed_out": False}
    return {"exit_code": 0, "output": f"ran: {command[:40]}", "timed_out": False}

  async def read_file(self, path: str) -> bytes:
    if path in self.files:
      return self.files[path]
    raise RuntimeError(f"missing {path}")

  async def write_file(self, path: str, data, append: bool = False) -> int:
    raw = data.encode("utf-8") if isinstance(data, str) else data
    self.files[path] = (self.files.get(path, b"") + raw) if append else raw
    return len(self.files[path])


def _make_chunk(text=None, tool_calls=None, finish=None, usage=None):
  delta = types.SimpleNamespace(
      content=text,
      tool_calls=tool_calls,
      reasoning_content=None,
      reasoning=None,
      model_extra={},
  )
  choice = types.SimpleNamespace(delta=delta, finish_reason=finish)
  return types.SimpleNamespace(choices=[choice], usage=usage)


class FakeStream:
  def __init__(self, chunks):
    self._chunks = list(chunks)

  def __aiter__(self):
    return self

  async def __anext__(self):
    if not self._chunks:
      raise StopAsyncIteration
    return self._chunks.pop(0)


class FakeClient:
  """Scripted fake AsyncOpenAI client returning a sequence of streamed replies."""

  def __init__(self, script):
    self.script = list(script)
    self.calls = []
    self.chat = types.SimpleNamespace(
        completions=types.SimpleNamespace(create=self._create)
    )

  async def _create(self, **kwargs):
    self.calls.append(kwargs)
    return FakeStream(self.script.pop(0))


class HarnessOfflineTests(unittest.IsolatedAsyncioTestCase):
  async def test_phase1_vision_and_l2_gate_fix_loop(self):
    session = FakeSession()
    session.files["/app/drawing.png"] = b"\x89PNG\r\n\x1a\nfakepngbytes"
    session.l2_fail_once = True

    tc = types.SimpleNamespace(
        index=0,
        id="call_1",
        function=types.SimpleNamespace(
            name="view_image",
            arguments=json.dumps({"path": "/app/drawing.png"}),
            model_extra={},
        ),
        model_extra={},
    )
    usage = types.SimpleNamespace(
        prompt_tokens=100,
        completion_tokens=20,
        prompt_tokens_details=types.SimpleNamespace(cached_tokens=0),
    )
    fake_client = FakeClient([
        [_make_chunk(tool_calls=[tc], finish="tool_calls", usage=usage)],
        [_make_chunk(text="Initial draft done.", finish="stop", usage=usage)],
        [_make_chunk(text="Fixed #REF! and verified.", finish="stop", usage=usage)],
    ])

    pool = harness_core.MCPPool(session)
    agent = harness_core.RoleAgent(
        session,
        pool,
        role_name="worker",
        system_prompt="sys",
        read_only=False,
        enable_vision=True,
        enable_l2_gate=True,
        client_override=fake_client,
    )
    result = await agent.run_turn("Inspect drawing and deliver out.xlsx")
    self.assertEqual(result, "Fixed #REF! and verified.")
    # Confirm image_url was attached in a user message on call 2
    second_msgs = fake_client.calls[1]["messages"]
    img_msgs = [
        m
        for m in second_msgs
        if m["role"] == "user"
        and isinstance(m["content"], list)
        and any(p.get("type") == "image_url" for p in m["content"])
    ]
    self.assertEqual(len(img_msgs), 1)
    # Confirm L2 Gate triggered a 3rd call with #REF! defect
    third_msgs = fake_client.calls[2]["messages"]
    self.assertIn("#REF!", third_msgs[-1]["content"])

    # Confirm image stripping during compact()
    stripped = agent._strip_old_images()
    self.assertEqual(stripped, 1)

  async def test_phase2_route_c_planner_worker_verifier_loop(self):
    session = FakeSession()
    usage = types.SimpleNamespace(
        prompt_tokens=100,
        completion_tokens=20,
        prompt_tokens_details=types.SimpleNamespace(cached_tokens=0),
    )
    script = [
        # Stage 0 Planner
        [_make_chunk(text="Contract: deliver /app/out.xlsx", finish="stop", usage=usage)],
        # Stage 1-2 Worker
        [_make_chunk(text="Delivered /app/out.xlsx v1", finish="stop", usage=usage)],
        # Stage 4 Verifier Round 1 -> finds defect
        [_make_chunk(text="1. Unit mismatch in /app/out.xlsx cell C4", finish="stop", usage=usage)],
        # Fix Round 1 Worker -> fixes defect
        [_make_chunk(text="Fixed unit mismatch in /app/out.xlsx v2", finish="stop", usage=usage)],
        # Stage 4 Verifier Round 2 -> PASS
        [_make_chunk(text="PASS", finish="stop", usage=usage)],
    ]
    shared_client = FakeClient(script)

    orig_make = harness_core.make_client
    orig_env = dict(os.environ)
    try:
      harness_core.make_client = lambda: shared_client
      os.environ["HARNESS_MODE"] = "route_c"
      os.environ["ENABLE_VISION"] = "1"
      os.environ["ENABLE_L2_GATE"] = "1"
      os.environ["ENABLE_L3_VERIFIER"] = "1"
      os.environ["MAX_FIX_ROUNDS"] = "3"
      ans = await serve.solve(session)
      self.assertEqual(ans, "Fixed unit mismatch in /app/out.xlsx v2")
      self.assertEqual(len(shared_client.calls), 5)
    finally:
      harness_core.make_client = orig_make
      os.environ.clear()
      os.environ.update(orig_env)


if __name__ == "__main__":
  unittest.main()
