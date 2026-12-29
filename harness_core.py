"""Core hardened agent loop for PLE Route C harness.

Inherits all protocol, streaming, thought_signature, Claude thinking_blocks,
prompt-caching, MCP catalog routing, retry, and context-compaction safeguards
from the official `custom-openai` reference harness, and adds:
- Reusable RoleAgent supporting read-only (Planner / Verifier) and read-write
  (Worker) roles with per-stage deadline reserves.
- Shared MCP server pool across roles in a single task session.
- Optional native multimodal image attachment queue (`view_image`, `render_pdf`)
  with automatic image stripping during context compaction.
- Optional deterministic L2 Deliverable Gate before finalizing.
"""

from __future__ import annotations

import asyncio
import json
import os
import posixpath
import re
import types
from typing import Any

import l2_gate
import openai
import prompts
import taskbridge
import tools_vision

MODEL = os.environ.get("MODEL_NAME", "")
MAX_EFFORT_MODELS = ("claude", "glm", "gpt-6", "deepseek-v4")
EFFORT = os.environ.get("REASONING_EFFORT") or (
    "max" if any(m in MODEL.lower() for m in MAX_EFFORT_MODELS) else "high"
)
RESPONSES_MODELS = ("gpt-6",)
RESPONSES_ONLY = re.compile(
    r"/v1/responses|not supported.{0,80} in /v1/chat/completions"
)
CACHE_MARK = "claude" in MODEL.lower()
COMPACT_AT_TOKENS = int(os.environ.get("COMPACT_AT_TOKENS", "300000"))
TOOL_RESULT_CHARS = 30_000
DIRECT_MCP_CHARS = 40_000
MAX_TOOLS = 128
KEEP_RECENT_RESULTS = 12
FINISH_MARGIN_SEC = 180
RETRY_WAITS = (5, 15, 30, 60, 120)

CONTEXT_FULL = re.compile(
    r"context.?(length|window|size|limit)|maximum context|too many"
    r" tokens|prompt is too long|maximum prompt length"
    r"|(input|prompt|request|messages?)\b[^.]{0,40}(too long|exceed)"
    r"|exceed[^.]{0,40}(token|context)",
    re.I,
)
WINDOW_RE = re.compile(
    r"maximum context length (?:is |of )?(\d+)"
    r"|context (?:window|length|size)(?: limit)?(?: is| of)? (\d+)"
    r"|tokens? > (\d+) maximum|maximum number of tokens allowed \((\d+)\)"
    r"|maximum prompt length is (\d+)",
    re.I,
)
PROMPT_RE = re.compile(
    r"(\d+) input tokens|(\d+) in the messages|prompt is too long: (\d+)"
    r"|input token count \((\d+)\)|request contains (\d+) tokens",
    re.I,
)
MIN_OUTPUT = 1024
UNREAD_KEEP = 600
CONTEXT_MARGIN = 1024
UNSUPPORTED = re.compile(
    r"unsupported|unrecogni[sz]ed|unknown|not supported|does not support|not"
    r" (allowed|permitted)|extra (inputs|fields)|unexpected",
    re.I,
)
CALL_FIELDS = {"index", "id", "type", "function"}
FUNCTION_FIELDS = {"name", "arguments"}
DELTA_FIELDS = {
    "role",
    "content",
    "tool_calls",
    "function_call",
    "refusal",
    "audio",
    "annotations",
    "reasoning_content",
    "reasoning",
}
BAD_REQUEST = frozenset({
    "invalid_request_error",
    "context_length_exceeded",
    "invalid_value",
    "invalid_prompt",
})


def make_client() -> openai.AsyncOpenAI:
  return openai.AsyncOpenAI(
      base_url=os.environ.get("MODEL_BASE_URL"),
      api_key=os.environ.get("MODEL_API_KEY") or "none",
      max_retries=0,
      timeout=900,
  )


def tool(
    name: str, description: str, required: list[str], **properties: Any
) -> dict[str, Any]:
  return {
      "type": "function",
      "function": {
          "name": name,
          "description": description,
          "parameters": {
              "type": "object",
              "properties": properties,
              "required": required,
          },
      },
  }


READ_ONLY_TOOLS = [
    tool(
        "bash",
        "Run a bash command in the task container and return its exit code and"
        " output. Each call starts a new shell in the working directory: only"
        " files persist between calls.",
        ["command"],
        command={"type": "string"},
        timeout_sec={
            "type": "integer",
            "description": "Stop the command after this many seconds (default 120).",
        },
    ),
    tool(
        "read_file",
        "Read a text file from the task container.",
        ["path"],
        path={"type": "string"},
    ),
]

WRITE_TOOLS = [
    tool(
        "write_file",
        "Create or overwrite a file in the task container; parent directories"
        " are created.",
        ["path", "content"],
        path={"type": "string"},
        content={"type": "string"},
        append={
            "type": "boolean",
            "description": "Add to the end of the file instead (write a large file in parts).",
        },
    ),
    tool(
        "edit_file",
        "Replace exact text in a file. old_text must occur exactly once unless"
        " replace_all is true.",
        ["path", "old_text", "new_text"],
        path={"type": "string"},
        old_text={"type": "string"},
        new_text={"type": "string"},
        replace_all={"type": "boolean"},
    ),
]

MCP_META_TOOLS = [
    tool(
        "mcp_find",
        "Show the description and parameters of the task's own tools that match a query.",
        ["query"],
        query={
            "type": "string",
            "description": "A tool name, or words describing what you need.",
        },
    ),
    tool(
        "mcp_call",
        "Run one of the task's own tools.",
        ["tool", "arguments"],
        tool={"type": "string", "description": "The tool's name as listed."},
        arguments={"type": "object"},
    ),
]


def clip(text: str, limit: int = TOOL_RESULT_CHARS) -> str:
  if len(text) <= limit:
    return text
  head = limit * 2 // 3
  return (
      f"{text[:head]}\n[... {len(text) - limit} characters cut ...]\n"
      f"{text[-(limit - head):]}"
  )


def parse_arguments(call: dict[str, Any]) -> dict[str, Any] | str:
  def reject(constant):
    raise ValueError(f"{constant} is not valid JSON")

  try:
    args = json.loads(call["arguments"] or "{}", parse_constant=reject)
    if not isinstance(args, dict):
      raise ValueError("the arguments must be a JSON object")
    call["arguments"] = (
        json.dumps(args, ensure_ascii=False)
        .encode("utf-8", "replace")
        .decode("utf-8")
    )
    return args
  except ValueError as exc:
    call["arguments"] = "{}"
    return (
        f"error: the arguments are not a valid JSON object ({exc}); send the"
        " call again"
    )


def unique_name(name: str, taken: Any) -> str:
  candidate, n = name[:64], 1
  while candidate in taken:
    n += 1
    candidate = f"{name[:63 - len(str(n))]}_{n}"
  return candidate


def visible(text: str) -> str:
  return re.sub(r"<think>.*?(</think>|$)", "", text or "", flags=re.S).strip()


def extra_fields(part: Any, known: set[str]) -> dict[str, Any]:
  fields = getattr(part, "model_extra", None) or {}
  return {k: v for k, v in fields.items() if k not in known and v is not None}


def thinking_blocks(
    blocks: list[dict[str, Any]], new: list[Any]
) -> list[dict[str, Any]]:
  out = [dict(b) for b in blocks]
  for b in new:
    if not isinstance(b, dict):
      continue
    last = out[-1] if out else None
    if (
        last is None
        or last.get("signature")
        or last.get("data")
        or b.get("data")
        or last.get("type") != b.get("type")
    ):
      out.append(dict(b))
      continue
    last["thinking"] = (last.get("thinking") or "") + (b.get("thinking") or "")
    if b.get("signature"):
      last["signature"] = b["signature"]
  return out


def merged(old: Any, new: Any, key: str = "") -> Any:
  if key == "thinking_blocks" and isinstance(new, list):
    return thinking_blocks(old if isinstance(old, list) else [], new)
  if isinstance(old, dict) and isinstance(new, dict):
    return {**old, **{k: merged(old.get(k), v, k) for k, v in new.items()}}
  if isinstance(old, list) and isinstance(new, list):
    return old + new
  return new


def signed(block: Any) -> bool:
  return isinstance(block, dict) and bool(
      block.get("signature") or block.get("data")
  )


def drop_thinking(
    message: dict[str, Any], unless: Any = lambda block: False
) -> dict[str, Any]:
  if isinstance(message.get("thinking_blocks"), list):
    message["thinking_blocks"] = [
        b for b in message["thinking_blocks"] if unless(b)
    ]
  fields = message.get("provider_specific_fields")
  if isinstance(fields, dict) and isinstance(
      fields.get("thinking_blocks"), list
  ):
    message["provider_specific_fields"] = {
        **fields,
        "thinking_blocks": [b for b in fields["thinking_blocks"] if unless(b)],
    }
  return message


def marked(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
  if not CACHE_MARK:
    return messages
  out = list(messages)
  for i in {0, len(out) - 1}:
    m, content = out[i], out[i].get("content")
    if isinstance(content, str) and content:
      out[i] = {
          **m,
          "content": [{
              "type": "text",
              "text": content,
              "cache_control": {"type": "ephemeral"},
          }],
      }
    else:
      out[i] = {**m, "cache_control": {"type": "ephemeral"}}
  return out


def response_input(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
  items = []
  for m in messages:
    if m["role"] == "tool":
      items.append({
          "type": "function_call_output",
          "call_id": m["tool_call_id"],
          "output": m["content"],
      })
    elif m["role"] != "assistant":
      items.append({"role": m["role"], "content": m["content"]})
    elif "output_items" in m:
      calls = iter(m.get("tool_calls") or [])
      for item in m["output_items"]:
        call = None
        if item.get("type") == "function_call":
          call = next(calls, None)
        if call:
          item = {
              **item,
              "call_id": call["id"],
              "name": call["function"]["name"],
              "arguments": call["function"]["arguments"],
          }
        items.append(item)
    else:
      if m.get("content"):
        items.append({"role": "assistant", "content": m["content"]})
      items += [
          {
              "type": "function_call",
              "call_id": c["id"],
              "name": c["function"]["name"],
              "arguments": c["function"]["arguments"],
          }
          for c in m.get("tool_calls") or []
      ]
  return items


def chat_usage(usage: Any) -> Any:
  if usage is None:
    return None
  details = getattr(usage, "input_tokens_details", None)
  return types.SimpleNamespace(
      prompt_tokens=usage.input_tokens or 0,
      completion_tokens=usage.output_tokens or 0,
      prompt_tokens_details=types.SimpleNamespace(
          cached_tokens=getattr(details, "cached_tokens", 0) or 0
      ),
  )


class MCPServer(taskbridge.MCPClient):
  def __init__(self, session: taskbridge.Session, spec: dict[str, Any]):
    super().__init__(session, spec["url"], client="ple-route-c")
    self.name = spec["name"]
    self.tools: list[dict[str, Any]] = []

  async def start(self) -> None:
    await self.initialize()
    self.tools = await self.list_tools()

  async def call(self, name: str, arguments: dict[str, Any]) -> str:
    result = await self.call_tool(name, arguments)
    parts = []
    content = (
        result.get("content") if isinstance(result.get("content"), list) else []
    )
    for item in content:
      kind = item.get("type") if isinstance(item, dict) else None
      if kind == "text":
        parts.append(str(item.get("text", "")))
      elif kind == "resource":
        parts.append(json.dumps(item.get("resource"))[:TOOL_RESULT_CHARS])
      elif kind == "resource_link":
        parts.append(json.dumps(item)[:TOOL_RESULT_CHARS])
      else:
        parts.append(f"[{kind or 'unknown'} content not shown]")
    if not parts and result.get("structuredContent") is not None:
      parts.append(json.dumps(result["structuredContent"]))
    text = "\n".join(parts) or "(no content)"
    return f"error: {text}" if result.get("isError") else text


class MCPPool:
  """Connects once to all task MCP servers and shares them across roles."""

  def __init__(self, session: taskbridge.Session):
    self.session = session
    self.mcp: dict[str, tuple[MCPServer, dict[str, Any]]] = {}
    self.direct_functions: list[dict[str, Any]] = []
    self.use_catalog = False
    self.prompt_note = ""

  async def connect(self) -> None:
    for spec in self.session.mcp_servers:
      server = MCPServer(self.session, spec)
      try:
        await server.start()
      except (taskbridge.TaskError, RuntimeError, ValueError) as exc:
        await self.session.log(f"MCP server {server.name} unavailable: {exc}")
        continue
      for t in server.tools:
        name = re.sub(r"[^A-Za-z0-9_-]", "_", f"{server.name}__{t['name']}")
        self.mcp[unique_name(name, self.mcp)] = (server, t)
      await self.session.log(
          f"MCP server {server.name}: {len(server.tools)} tools"
      )
    if not self.mcp:
      return
    functions = [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": (t.get("description") or t["name"])[:1024],
                "parameters": (
                    {
                        k: v
                        for k, v in (t.get("inputSchema") or {}).items()
                        if k != "$schema"
                    }
                    or {"type": "object", "properties": {}}
                ),
            },
        }
        for name, (_, t) in self.mcp.items()
    ]
    if (
        len(json.dumps(functions)) <= DIRECT_MCP_CHARS
        and len(functions) <= MAX_TOOLS - 8
    ):
      self.direct_functions = functions
      self.use_catalog = False
      self.prompt_note = prompts.MCP_DIRECT
    else:
      self.use_catalog = True
      servers: dict[str, list[str]] = {}
      for name, (server, _) in self.mcp.items():
        servers.setdefault(server.name, []).append(name)
      self.prompt_note = prompts.MCP_CATALOG.format(
          catalog="\n".join(
              f"{s}: {', '.join(names)}" for s, names in servers.items()
          )
      )

  def tool_specs(self) -> list[dict[str, Any]]:
    if not self.mcp:
      return []
    return list(MCP_META_TOOLS) if self.use_catalog else list(self.direct_functions)

  def find(self, query: str) -> str:
    words = [w for w in re.split(r"[^a-z0-9]+", query.lower()) if w]

    def score(item):
      name, (_, t) = item
      text = f"{name} {t.get('description') or ''}".lower()
      return (
          (query == name) * 100
          + sum(w in name.lower() for w in words) * 3
          + sum(w in text for w in words)
      )

    best = [
        item
        for item in sorted(self.mcp.items(), key=score, reverse=True)[:8]
        if score(item) > 0
    ]
    if not best:
      return (
          f"no tool matches {query!r}; the names are listed in the system prompt"
      )
    found = [
        f"{name}: {(t.get('description') or '')[:400]}\nparameters:"
        f" {json.dumps(t.get('inputSchema') or {})}"
        for name, (_, t) in best
    ]
    while len(found) > 1 and len("\n\n".join(found)) > TOOL_RESULT_CHARS:
      found.pop()
    return "\n\n".join(found)


class Reply:
  def __init__(self):
    self.text, self.reasoning, self.calls, self.usage, self.finish = (
        "",
        "",
        {},
        None,
        None,
    )
    self.extra: dict[str, Any] = {}
    self._by_index: dict[int, int] = {}
    self._by_id: dict[str, int] = {}
    self._last: int | None = None

  def add_call(self, part: Any) -> None:
    index = getattr(part, "index", None)
    call_id = getattr(part, "id", None) or ""
    function = getattr(part, "function", None)
    name = (getattr(function, "name", None) or "") if function else ""
    key = self._by_index.get(index) if index is not None else None
    if key is not None and call_id and self.calls[key]["id"] not in ("", call_id):
      key = None
    if (
        key is not None
        and not call_id
        and name
        and self._another_call(self.calls[key], name)
    ):
      key = None
    if key is None and call_id:
      key = self._by_id.get(call_id)
    if (
        key is None
        and index is None
        and not call_id
        and self._last is not None
        and not (name and self._another_call(self.calls[self._last], name))
    ):
      key = self._last
    if key is None:
      key = len(self.calls)
      self.calls[key] = {
          "id": "",
          "name": "",
          "arguments": "",
          "extra": {},
          "function_extra": {},
      }
    if index is not None:
      self._by_index[index] = key
    if call_id:
      self._by_id[call_id] = key
    call = self.calls[key]
    call["id"] = call["id"] or call_id
    call["name"] = call["name"] or name
    call["arguments"] += (
        (getattr(function, "arguments", None) or "") if function else ""
    )
    call["extra"] = merged(call["extra"], extra_fields(part, CALL_FIELDS))
    if function:
      call["function_extra"] = merged(
          call["function_extra"], extra_fields(function, FUNCTION_FIELDS)
      )
    self._last = key

  @staticmethod
  def _another_call(call: dict[str, Any], name: str) -> bool:
    if not call["name"]:
      return False
    if name != call["name"]:
      return True
    try:
      return isinstance(json.loads(call["arguments"]), dict)
    except ValueError:
      return False

  def message(self) -> dict[str, Any]:
    message: dict[str, Any] = {
        **self.extra,
        "role": "assistant",
        "content": self.text or None,
    }
    if self.calls:
      message["tool_calls"] = [
          {
              **c["extra"],
              "id": c["id"],
              "type": "function",
              "function": {
                  **c["function_extra"],
                  "name": c["name"],
                  "arguments": c["arguments"],
              },
          }
          for c in self.calls.values()
      ]
    if self.reasoning:
      message["reasoning_content"] = self.reasoning
    return drop_thinking(message, unless=signed)


class OutOfTime(Exception):
  pass


class CutOff(asyncio.TimeoutError):
  pass


class StreamBadRequest(openai.OpenAIError):
  pass


class StreamCut(openai.OpenAIError):
  pass


def stream_error(error: Any) -> openai.OpenAIError:
  def field(name: str) -> Any:
    return error.get(name) if isinstance(error, dict) else getattr(error, name, None)

  message = str(field("message") or "")
  named = {field("type"), field("code")} & BAD_REQUEST
  if named or CONTEXT_FULL.search(message):
    return StreamBadRequest(message)
  return StreamCut(f"the stream reported an error: {message}")


class RoleAgent:
  """A reusable conversational agent role (Planner, Worker, or Verifier)."""

  def __init__(
      self,
      session: taskbridge.Session,
      mcp_pool: MCPPool,
      *,
      role_name: str,
      system_prompt: str,
      read_only: bool = False,
      enable_vision: bool = False,
      enable_l2_gate: bool = False,
      update_final_message: bool = True,
      client_override: Any = None,
  ):
    self.session = session
    self.mcp_pool = mcp_pool
    self.role_name = role_name
    self.read_only = read_only
    self.enable_vision = enable_vision
    self.enable_l2_gate = enable_l2_gate
    self.update_final_message = update_final_message
    self.client = client_override or make_client()

    self.tools = list(READ_ONLY_TOOLS)
    if not read_only:
      self.tools += list(WRITE_TOOLS)
    if enable_vision:
      self.tools += tools_vision.vision_tool_specs()
    self.tools += mcp_pool.tool_specs()

    self.messages: list[dict[str, Any]] = [
        {"role": "system", "content": system_prompt}
    ]
    self.pending_images: list[tuple[str, str]] = []
    self.prompt_tokens = 0
    self.output_ceiling = int(os.environ.get("MAX_OUTPUT_TOKENS", "65536"))
    self.context_window: int | None = None
    self.max_output = self.output_ceiling
    self.token_limit = "max_completion_tokens"
    self.effort: dict[str, Any] = {"reasoning_effort": EFFORT}
    self.responses = MODEL.lower().startswith(RESPONSES_MODELS)
    self.finish_margin = FINISH_MARGIN_SEC
    self.last_l2_report = ""

  async def run_turn(
      self,
      user_prompt: str,
      *,
      reserve_sec: float | None = None,
      max_l2_retries: int = 2,
      max_turns: int | None = None,
      checkpoint_turn: int | None = None,
  ) -> str:
    """Appends `user_prompt` and runs tool calls until a final reply or budget cap."""
    left = self.session.time_left()
    if reserve_sec is None:
      self.finish_margin = (
          FINISH_MARGIN_SEC
          if left is None
          else min(FINISH_MARGIN_SEC, max(left, 0) / 4)
      )
    else:
      self.finish_margin = reserve_sec

    self.messages.append({"role": "user", "content": user_prompt})
    nudges, head, l2_attempts, turns = 0, "", 0, 0

    while True:
      turns += 1
      if max_turns is not None and turns > max_turns:
        await self.session.log(
            f"[{self.role_name}] reached max_turns={max_turns}; wrapping up stage"
        )
        return await self.finish(
            f"You have reached the turn budget ({max_turns} turns) for this stage."
        )
      left = self.session.time_left()
      if left is not None and left < self.finish_margin:
        return await self.finish("Time is almost up for this stage.")
      try:
        reply = await self.complete(head=head)
      except OutOfTime:
        return await self.finish(
            "Time is almost up, and the model is not answering."
        )
      except CutOff:
        return await self.finish("Time is almost up for this stage.")

      arguments = [parse_arguments(call) for call in reply.calls.values()]
      if reply.text or reply.calls:
        self.messages.append(reply.message())
      text = visible(head + reply.text)
      if text and self.update_final_message:
        self.session.final_message = text

      if not reply.calls:
        if visible(reply.text) and reply.finish == "length":
          nudges, head = 0, head + reply.text
          self.messages.append({
              "role": "user",
              "content": (
                  f"Your reply was cut off at the {self.max_output}-token"
                  " output limit. Continue where it stopped, and put long"
                  " content in files with write_file rather than in a reply."
              ),
          })
          continue
        if visible(reply.text) or nudges >= 6:
          if (
              self.enable_l2_gate
              and not self.read_only
              and l2_attempts < max_l2_retries
          ):
            rem = self.session.time_left()
            if rem is None or rem > self.finish_margin + 90:
              passed, report = await l2_gate.run_l2_gate(self.session)
              self.last_l2_report = report
              await self.session.log(f"[{self.role_name}] {report[:600]}")
              if not passed:
                l2_attempts += 1
                nudges, head = 0, ""
                self.messages.append({
                    "role": "user",
                    "content": (
                        "Before finishing, the deterministic L2 Deliverable"
                        " Gate flagged issues:\n\n"
                        f"{report}\n\n"
                        "Fix every issue above, verify your files, and then"
                        " reply with your final summary."
                    ),
                })
                continue
          return text or self.session.final_message
        nudges += 1
        if reply.finish == "length":
          await self.session.log(
              f"[{self.role_name}] reasoning hit {self.max_output}-token limit"
              f" with no visible output/tool call (nudge {nudges}/6)"
          )
          self.messages.append({
              "role": "user",
              "content": (
                  f"Your internal reasoning hit the {self.max_output}-token"
                  " output limit before emitting a tool call or reply. Keep"
                  " your reasoning brief and immediately emit a concrete tool"
                  " call (such as bash or write_file) to advance the task."
              ),
          })
        else:
          self.messages.append({
              "role": "user",
              "content": (
                  "Continue the task with a concrete tool call; when all"
                  " deliverables are written and verified, answer with your"
                  " summary."
              ),
          })
        continue

      nudges, head = 0, ""
      self.pending_images.clear()
      for call, args in zip(reply.calls.values(), arguments):
        result = (
            await self.run_tool(call["name"], args)
            if isinstance(args, dict)
            else args
        )
        if reply.finish == "length" and isinstance(args, str):
          result += (
              f" Your reply hit the {self.max_output}-token output limit; write"
              " large files in parts."
          )
        self.messages.append(
            {"role": "tool", "tool_call_id": call["id"], "content": result}
        )
      left = self.session.time_left()
      if left is not None:
        rem_turns = f", {max_turns - turns} turns left in stage" if max_turns is not None else ""
        self.messages[-1]["content"] += f"\n[{int(left // 60)} minutes left{rem_turns}]"
      if (
          checkpoint_turn is not None
          and turns == checkpoint_turn
          and not self.read_only
      ):
        self.messages.append({
            "role": "user",
            "content": (
                f"Milestone checkpoint (turn {turns}/{max_turns}): Stop exploring"
                " endless variants. Immediately write your best feasible"
                " deliverable to the exact required output path(s), test the"
                " actual written file with any workspace validator/oracle, and"
                " use any remaining turns only for targeted fixes or bounded"
                " optimization before finishing."
            ),
        })
      if (
          max_turns is not None
          and turns == max_turns - 5
          and not self.read_only
      ):
        self.messages.append({
            "role": "user",
            "content": (
                f"URGENT WRAP-UP (only 5 turns left before stage limit"
                f" {max_turns}): Stop debugging new experiments! Immediately"
                " run your build/packaging script so EVERY required deliverable"
                " (including submission.zip if required) exists on disk at its"
                " exact path, verify it is non-empty and schema-valid, and"
                " prepare your final summary."
            ),
        })

      if self.pending_images:
        parts: list[dict[str, Any]] = [{
            "type": "text",
            "text": "Visual inspection images requested by your tool call(s):",
        }]
        for label, data_uri in self.pending_images:
          parts.append({"type": "text", "text": f"Image: {label}"})
          parts.append({"type": "image_url", "image_url": {"url": data_uri}})
        self.messages.append({"role": "user", "content": parts})
        self.pending_images.clear()

      if self.prompt_tokens > self.compact_at():
        await self.compact()
      else:
        # Proactively prune plain-text reasoning_content older than the last assistant turn
        # so multi-hour tool loops never bloat request payloads.
        self.strip_old_reasoning(keep_last=1)

  async def finish(self, why: str) -> str:
    self.messages.append({
        "role": "user",
        "content": (
            f"{why} Stop working now and answer with your final summary: what"
            " you delivered, where, and the key results."
        ),
    })
    left = self.session.time_left()
    reserve = (
        0 if left is None else left - max(5, taskbridge.time_share(left, 30))
    )
    try:
      text = visible(
          (await self.complete(tool_choice="none", reserve=reserve, head="")).text
      )
    except (CutOff, openai.OpenAIError, OutOfTime):
      text = ""
    if text and self.update_final_message:
      self.session.final_message = text
    return text or self.session.final_message

  async def complete(
      self,
      tool_choice: str = "auto",
      reserve: float | None = None,
      head: str | None = None,
  ) -> Reply:
    reserve = self.finish_margin if reserve is None else reserve
    waits = iter(RETRY_WAITS)
    while True:
      try:
        reply = await self.stream(self.messages, tool_choice, reserve, head)
        if reply.finish is None:
          raise StreamCut("the stream ended without a finish reason")
        await self.record(reply)
        return reply
      except openai.APIStatusError as exc:
        body_text = ""
        try:
          body_text = (exc.response.text or "")[:600] if getattr(exc, "response", None) is not None else ""
        except Exception:
          pass
        err_detail = f"{exc} | body={body_text}" if body_text and body_text not in str(exc) else str(exc)
        if exc.status_code == 400:
          await self.session.log(
              f"[{self.role_name}] HTTP 400 (msgs={len(self.messages)}, est_tok={self.estimate_prompt_tokens()}): {err_detail[:500]}"
          )
          if await self.remedy(err_detail):
            continue
        if not (exc.status_code in (408, 409, 429) or exc.status_code >= 500):
          raise
        failure = exc
      except StreamBadRequest as exc:
        if await self.remedy(str(exc)):
          continue
        raise
      except (openai.APIError, StreamCut) as exc:
        failure = exc
      wait = next(waits, None)
      if wait is None:
        raise failure
      left = self.session.time_left()
      if left is not None and left - wait < reserve:
        await self.session.log(
            f"[{self.role_name}] model call failed ({str(failure)[:300]}); no"
            f" time left to wait {wait}s"
        )
        raise OutOfTime(str(failure)[:300]) from failure
      await self.session.log(
          f"[{self.role_name}] model call failed ({str(failure)[:300]});"
          f" retrying in {wait}s"
      )
      await asyncio.sleep(wait)

  def strip_old_reasoning(self, keep_last: int = 1) -> int:
    """Strips plain-text `reasoning_content` from older assistant messages.

    Signed thinking fields (`thinking_blocks` for Claude, `extra_content` /
    thought signatures for Gemini) are left untouched.
    """
    asst_indices = [
        i for i, m in enumerate(self.messages) if m.get("role") == "assistant"
    ]
    cutoff = len(asst_indices) - keep_last
    removed = 0
    for idx in asst_indices[: max(0, cutoff)]:
      if self.messages[idx].pop("reasoning_content", None) is not None:
        removed += 1
    return removed

  async def remedy(self, error: str) -> bool:
    if CONTEXT_FULL.search(error):
      if self.strip_old_reasoning(keep_last=0):
        await self.session.log(f"[{self.role_name}] remedy: stripped reasoning_content after context error")
        return True
      sent, measured = self.max_output, self.learn_context(error)
      if measured and self.room() >= MIN_OUTPUT and self.output_limit() < sent:
        return True
      return bool(
          await self.compact(force=True)
          or (not measured and self.output_limit() < sent)
          or self.cut_unread()
      )
    if (
        self.use_responses(error)
        or self.use_max_tokens(error)
        or self.drop_effort(error)
        or self.shrink_output(error)
    ):
      return True
    # Fallback for opaque 400s (e.g., reverse-proxy body limit or huge reasoning_content)
    if self.strip_old_reasoning(keep_last=0):
      await self.session.log(f"[{self.role_name}] remedy: stripped reasoning_content after opaque 400")
      return True
    if self.estimate_prompt_tokens() > 25_000 and await self.compact(force=True):
      await self.session.log(f"[{self.role_name}] remedy: forced compaction after opaque 400")
      return True
    if self.cut_unread():
      await self.session.log(f"[{self.role_name}] remedy: cut unread tool outputs after opaque 400")
      return True
    return False

  def use_responses(self, error: str) -> bool:
    if self.responses or not RESPONSES_ONLY.search(error):
      return False
    self.responses = True
    return True

  def use_max_tokens(self, error: str) -> bool:
    if (
        self.token_limit != "max_completion_tokens"
        or "max_completion_tokens" not in error
        or not UNSUPPORTED.search(error)
    ):
      return False
    self.token_limit = "max_tokens"
    return True

  def drop_effort(self, error: str) -> bool:
    if not self.effort or not re.search(r"reasoning[._]effort", error):
      return False
    self.effort = {}
    return True

  def shrink_output(self, error: str) -> bool:
    if UNSUPPORTED.search(error):
      return False
    limit = re.search(r"(\d+)\s*\(exclusive\)", error)
    stated = re.search(
        r"at most (\d+)|(\d+), which is the maximum|maximum (?:allowed"
        r" )?(?:number of )?(?:output|completion) tokens (?:is |of )?(\d+)",
        error,
        re.I,
    )
    if limit:
      new = int(limit.group(1)) - 1
    elif stated:
      new = int(next(g for g in stated.groups() if g))
    elif re.search(
        r"max_?(completion_)?tokens|maxOutputTokens|output tokens", error, re.I
    ):
      new = self.max_output // 2
    else:
      return False
    if new >= self.max_output or new < MIN_OUTPUT:
      return False
    self.output_ceiling = new
    return True

  def learn_context(self, error: str) -> bool:
    window, prompt = WINDOW_RE.search(error), PROMPT_RE.search(error)
    if window:
      self.context_window = int(next(g for g in window.groups() if g))
    if prompt:
      self.prompt_tokens = int(next(g for g in prompt.groups() if g))
    return bool(prompt and self.context_window)

  def room(self) -> int | None:
    return (
        self.context_window - self.prompt_tokens - CONTEXT_MARGIN
        if self.context_window
        else None
    )

  def output_limit(self) -> int:
    room = self.room()
    return (
        self.output_ceiling
        if room is None
        else max(MIN_OUTPUT, min(self.output_ceiling, room))
    )

  def compact_at(self) -> int:
    if not self.context_window:
      return COMPACT_AT_TOKENS
    room = min(self.output_ceiling, self.context_window // 2)
    return max(
        self.context_window // 4,
        min(COMPACT_AT_TOKENS, self.context_window - room - CONTEXT_MARGIN),
    )

  def estimate_prompt_tokens(self) -> int:
    total = 0
    for m in self.messages:
      content = m.get("content")
      if isinstance(content, list):
        # Count text chars + rough fixed estimate per image block
        for part in content:
          if part.get("type") == "image_url":
            total += 4000
          else:
            total += len(json.dumps(part))
      else:
        total += len(
            json.dumps({k: v for k, v in m.items() if k != "output_items"})
        )
    return total // 4

  async def stream(
      self,
      messages: list[dict[str, Any]],
      tool_choice: str,
      reserve: float,
      head: str | None = None,
  ) -> Reply:
    left = self.session.time_left()
    self.max_output = self.output_limit()
    reply = Reply()

    async def read():
      if self.responses:
        await self.respond(reply, messages, tool_choice)
        return
      stream = await self.client.chat.completions.create(
          model=MODEL,
          messages=marked(messages),
          tools=self.tools,
          tool_choice=tool_choice,
          stream=True,
          stream_options={"include_usage": True},
          **self.effort,
          **{self.token_limit: self.max_output},
      )
      async for chunk in stream:
        reply.usage = chunk.usage or reply.usage
        if not chunk.choices:
          continue
        delta = chunk.choices[0].delta
        reply.finish = chunk.choices[0].finish_reason or reply.finish
        reply.text += delta.content or ""
        reply.reasoning += (
            getattr(delta, "reasoning_content", None)
            or getattr(delta, "reasoning", None)
            or ""
        )
        reply.extra = merged(reply.extra, extra_fields(delta, DELTA_FIELDS))
        for part in delta.tool_calls or []:
          reply.add_call(part)

    try:
      timeout = None if left is None else max(1.0, left - reserve)
      await asyncio.wait_for(read(), timeout)
    except (asyncio.TimeoutError, asyncio.CancelledError) as exc:
      if head is not None and self.update_final_message:
        self.session.final_message = (
            visible(head + reply.text) or self.session.final_message
        )
      if isinstance(exc, asyncio.CancelledError):
        raise
      raise CutOff() from None
    except openai.APIError as exc:
      said = {
          "message": getattr(exc, "message", None) or str(exc),
          "type": getattr(exc, "type", None),
          "code": getattr(exc, "code", None),
      }
      if isinstance(exc, openai.APIStatusError) or isinstance(
          stream_error(said), StreamCut
      ):
        raise
      raise StreamBadRequest(said["message"]) from exc

    for n, call in reply.calls.items():
      call["id"] = call["id"] or f"call_{n}_{len(self.messages)}"
      call["name"] = call["name"].split("<|")[0].strip()
    return reply

  async def respond(
      self, reply: Reply, messages: list[dict[str, Any]], tool_choice: str
  ) -> None:
    effort = self.effort.get("reasoning_effort")
    stream = await self.client.responses.create(
        model=MODEL,
        input=response_input(messages),
        tools=[
            {"type": "function", **t["function"], "strict": False}
            for t in self.tools
        ],
        tool_choice=tool_choice,
        stream=True,
        store=False,
        include=["reasoning.encrypted_content"],
        max_output_tokens=self.max_output,
        **({"reasoning": {"effort": effort}} if effort else {}),
    )
    async for event in stream:
      kind = getattr(event, "type", "")
      if kind == "response.output_text.delta":
        reply.text += event.delta or ""
      elif kind in ("error", "response.failed"):
        raise stream_error(
            getattr(getattr(event, "response", None), "error", None) or event
        )
      elif kind in ("response.completed", "response.incomplete"):
        done = event.response
        items = [i.model_dump(exclude_none=True) for i in done.output or []]
        reply.extra = {"output_items": items}
        reply.text = "".join(
            part.get("text", "")
            for item in items
            if item.get("type") == "message"
            for part in item.get("content") or []
            if part.get("type") == "output_text"
        )
        for item in items:
          if item.get("type") == "function_call":
            reply.calls[len(reply.calls)] = {
                "id": item.get("call_id") or "",
                "name": item.get("name") or "",
                "arguments": item.get("arguments") or "",
                "extra": {},
                "function_extra": {},
            }
        reply.usage = chat_usage(done.usage)
        reason = getattr(done.incomplete_details, "reason", None)
        if kind == "response.completed":
          reply.finish = "tool_calls" if reply.calls else "stop"
        else:
          reply.finish = reason if reason == "content_filter" else "length"

  async def record(self, reply: Reply) -> None:
    if reply.usage is None:
      self.prompt_tokens = self.estimate_prompt_tokens()
      return
    self.prompt_tokens = reply.usage.prompt_tokens or 0
    usage = reply.usage
    cached = (
        getattr(
            getattr(usage, "prompt_tokens_details", None), "cached_tokens", 0
        )
        or 0
    )
    await self.session.usage(
        MODEL, usage.prompt_tokens or 0, usage.completion_tokens or 0, cached
    )

  async def run_tool(self, name: str, args: dict[str, Any]) -> str:
    await self.session.log(f"[{self.role_name}] {name} {json.dumps(args)[:400]}")
    try:
      if name == "mcp_call":
        name, args = str(args.get("tool", "")), args.get("arguments") or {}
        args = json.loads(args) if isinstance(args, str) else args
        if name not in self.mcp_pool.mcp:
          return f"error: no tool named {name!r}; use mcp_find"
      if name in self.mcp_pool.mcp:
        server, t = self.mcp_pool.mcp[name]
        return clip(await server.call(t["name"], args))
      if name == "mcp_find":
        return self.mcp_pool.find(str(args.get("query", "")))
      if name == "view_image" and self.enable_vision:
        return await tools_vision.handle_view_image(
            self.session, self.pending_images, **args
        )
      if name == "render_pdf" and self.enable_vision:
        return await tools_vision.handle_render_pdf(
            self.session, self.pending_images, **args
        )
      if self.read_only and name in ("write_file", "edit_file"):
        return f"error: {name} is disabled in read-only role ({self.role_name})"
      handler = {
          "bash": self.bash,
          "read_file": self.read_file,
          "write_file": self.write_file,
          "edit_file": self.edit_file,
      }.get(name)
      return (
          clip(await handler(**args))
          if handler
          else f"error: there is no tool named {name}"
      )
    except taskbridge.TaskError as exc:
      return f"error: {exc}"
    except (
        AttributeError,
        KeyError,
        TypeError,
        ValueError,
        RuntimeError,
    ) as exc:
      return f"error: {type(exc).__name__}: {exc}"

  def path(self, path: str) -> str:
    return (
        path
        if path.startswith("/")
        else posixpath.join(self.session.workdir, path)
    )

  async def bash(self, command: str, timeout_sec: int = 120) -> str:
    cap = int(self.session.limits.get("exec_timeout_sec") or 600)
    left = self.session.time_left()
    if left is not None:
      cap = min(cap, max(1, int(left - self.finish_margin)))
    result = await self.session.exec(
        command, taskbridge.positive_int(timeout_sec, 120, cap)
    )
    note = " (timed out)" if result.get("timed_out") else ""
    return (
        f"exit code {result['exit_code']}{note}\n"
        f"{result['output'] or '(no output)'}"
    )

  async def read_file(self, path: str) -> str:
    data = await self.session.read_file(self.path(path))
    if b"\0" in data[:8192]:
      hint = (
          " Use view_image/render_pdf if it is an image/PDF, or inspect with"
          " bash (python3, unzip -l, ...)."
          if self.enable_vision
          else " Inspect it with bash (python3, unzip -l, ...)."
      )
      return f"{path} is a binary file ({len(data)} bytes).{hint}"
    return data.decode("utf-8", "replace") or "(empty file)"

  async def write_file(
      self, path: str, content: str, append: bool = False
  ) -> str:
    size = await self.session.write_file(
        self.path(path), content, append=bool(append)
    )
    return f"{path} now holds {size} bytes"

  async def edit_file(
      self, path: str, old_text: str, new_text: str, replace_all: bool = False
  ) -> str:
    text = (await self.session.read_file(self.path(path))).decode("utf-8")
    count = text.count(old_text) if old_text else 0
    if count == 0:
      return f"error: old_text was not found in {path}"
    if count > 1 and not replace_all:
      return (
          f"error: old_text occurs {count} times in {path}; add context to make"
          " it unique, or set replace_all"
      )
    await self.session.write_file(
        self.path(path),
        text.replace(old_text, new_text, -1 if replace_all else 1),
    )
    return f"replaced {count if replace_all else 1} occurrence(s) in {path}"

  def unread(self) -> list[dict[str, Any]]:
    last = max(
        (n for n, m in enumerate(self.messages) if m["role"] == "assistant"),
        default=0,
    )
    return [m for m in self.messages[last:] if m["role"] == "tool"]

  def _strip_old_images(self) -> int:
    """Replaces old multimodal image_url payloads with text placeholders."""
    stripped = 0
    # Keep the last 2 messages untouched in case images were just attached.
    for m in self.messages[:-2]:
      if m.get("role") == "user" and isinstance(m.get("content"), list):
        has_img = any(p.get("type") == "image_url" for p in m["content"])
        if has_img:
          labels = [
              p.get("text", "")
              for p in m["content"]
              if p.get("type") == "text" and p.get("text")
          ]
          m["content"] = (
              "[Earlier visual inspection images removed to save context: "
              + "; ".join(labels)
              + "]"
          )
          stripped += 1
    return stripped

  async def compact(self, force: bool = False) -> bool:
    stripped_reasoning = self.strip_old_reasoning(keep_last=0)
    stripped = self._strip_old_images()
    unread = {id(m) for m in self.unread()}
    results = [
        (n, m) for n, m in enumerate(self.messages) if m["role"] == "tool"
    ]
    cuts, size = [], max(
        self.estimate_prompt_tokens(), self.prompt_tokens if force else 0
    )
    for n, m in results if force else results[:-KEEP_RECENT_RESULTS]:
      if force and self.context_window and size <= self.compact_at():
        break
      if len(m["content"]) > 600 and id(m) not in unread:
        size -= (len(m["content"]) - 400) // 4
        m["content"] = (
            m["content"][:400]
            + "\n[... removed to save context; run the tool again if needed ...]"
        )
        cuts.append(n)
    if cuts or stripped:
      await self.session.log(
          f"[{self.role_name}] context: stripped {stripped} image batch(es), cut"
          f" {len(cuts)} old tool results"
      )
      self.prompt_tokens = self.estimate_prompt_tokens()
      if not force or (
          self.context_window and self.prompt_tokens <= self.compact_at()
      ):
        return True
    # Fall back to summarization if still over limit.
    keep_from = max(
        2,
        len(self.messages) - 6,
    )
    while keep_from < len(self.messages) and self.messages[keep_from]["role"] == "tool":
      keep_from += 1
    if keep_from <= 2:
      return bool(cuts or stripped)
    middle = self.messages[2:keep_from]
    try:
      reply = await self.stream(
          self.messages[:keep_from]
          + [{"role": "user", "content": prompts.SUMMARY_PROMPT}],
          tool_choice="none",
          reserve=self.finish_margin,
      )
      summary = visible(reply.text) or "Earlier work summarized."
      await self.record(reply)
    except (CutOff, openai.OpenAIError, OutOfTime):
      summary = f"[{len(middle)} earlier messages dropped to fit context.]"
    self.messages = (
        self.messages[:2]
        + [{"role": "user", "content": f"Summary of earlier work:\n{summary}"}]
        + self.messages[keep_from:]
    )
    self.prompt_tokens = self.estimate_prompt_tokens()
    return True

  def cut_unread(self) -> bool:
    cut = False
    for m in self.unread():
      if len(m["content"]) > UNREAD_KEEP:
        m["content"] = clip(m["content"], UNREAD_KEEP)
        cut = True
    return cut
