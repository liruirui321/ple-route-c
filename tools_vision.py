"""Multimodal visual inspection tools (view_image, render_pdf) for the task container.

Images are rendered inside the task container (using pymupdf / pdftoppm / PIL),
read back via taskbridge, capped in byte size, and queued as data-URI image_url
parts to be attached right after the tool-result batch in a user message so both
Gemini and Claude OpenAI-compatible gateways accept them reliably.
"""

from __future__ import annotations

import base64
import json
import posixpath
from typing import Any

import taskbridge

MAX_IMAGE_BYTES = 3_500_000  # Keep individual data URIs well below 16 MiB frame cap


def vision_tool_specs() -> list[dict[str, Any]]:
  """Returns OpenAI function-tool specs for view_image and render_pdf."""
  return [
      {
          "type": "function",
          "function": {
              "name": "view_image",
              "description": (
                  "Inspect an image file (PNG/JPEG/WEBP) in the task container"
                  " visually. Optionally crop a normalized region [x0, y0, x1,"
                  " y1] in 0..1 to zoom into dense engineering drawings,"
                  " callouts, or tables."
              ),
              "parameters": {
                  "type": "object",
                  "properties": {
                      "path": {
                          "type": "string",
                          "description": "Path to the image file in the task container.",
                      },
                      "crop": {
                          "type": "array",
                          "items": {"type": "number"},
                          "description": (
                              "Optional normalized crop box [x0, y0, x1, y1]"
                              " with values in [0, 1]."
                          ),
                      },
                      "max_dim": {
                          "type": "integer",
                          "description": "Max width/height in pixels (default 2048).",
                      },
                  },
                  "required": ["path"],
              },
          },
      },
      {
          "type": "function",
          "function": {
              "name": "render_pdf",
              "description": (
                  "Render a 1-indexed page of a PDF in the task container to"
                  " PNG and inspect it visually. Supports DPI and optional"
                  " normalized crop [x0, y0, x1, y1] for zooming into drawing"
                  " details, title blocks, or schedules."
              ),
              "parameters": {
                  "type": "object",
                  "properties": {
                      "path": {
                          "type": "string",
                          "description": "Path to the PDF file in the task container.",
                      },
                      "page": {
                          "type": "integer",
                          "description": "1-indexed page number (default 1).",
                      },
                      "dpi": {
                          "type": "integer",
                          "description": "Render DPI (default 180; use 250-300 with crop for fine text).",
                      },
                      "crop": {
                          "type": "array",
                          "items": {"type": "number"},
                          "description": (
                              "Optional normalized crop box [x0, y0, x1, y1]"
                              " with values in [0, 1]."
                          ),
                      },
                  },
                  "required": ["path"],
              },
          },
      },
  ]


def _resolve(workdir: str, path: str) -> str:
  return path if path.startswith("/") else posixpath.join(workdir, path)


async def handle_view_image(
    session: taskbridge.Session,
    pending_images: list[tuple[str, str]],
    path: str,
    crop: list[float] | None = None,
    max_dim: int = 2048,
) -> str:
  """Reads (and optionally crops/resizes) an image in the task container."""
  full_path = _resolve(session.workdir, path)
  max_dim = max(256, min(int(max_dim or 2048), 4096))
  if crop and len(crop) == 4:
    crop_json = json.dumps([float(v) for v in crop])
    py = (
        "import json, sys, os\n"
        f"src = {full_path!r}\n"
        f"crop = {crop_json}\n"
        f"max_dim = {max_dim}\n"
        "out = '/tmp/_ple_view.png'\n"
        "from PIL import Image\n"
        "im = Image.open(src)\n"
        "w, h = im.size\n"
        "x0, y0, x1, y1 = [max(0.0, min(1.0, float(v))) for v in crop]\n"
        "box = (int(x0*w), int(y0*h), max(int(x0*w)+1, int(x1*w)), max(int(y0*h)+1, int(y1*h)))\n"
        "im = im.crop(box)\n"
        "im.thumbnail((max_dim, max_dim))\n"
        "im.save(out, 'PNG', optimize=True)\n"
        "print(f'{im.size[0]}x{im.size[1]}')\n"
    )
    res = await session.exec(f"python3 -c {json.dumps(py)}", timeout_sec=60)
    if res["exit_code"] != 0:
      return f"error: failed to crop image {path}: {res['output']}"
    target = "/tmp/_ple_view.png"
    label = f"{path} (crop={crop}, size={res['output'].strip()})"
  else:
    target = full_path
    label = path

  data = await session.read_file(target)
  if len(data) > MAX_IMAGE_BYTES:
    # Downscale in container to fit cleanly under frame cap.
    py = (
        f"src = {target!r}\n"
        f"max_dim = {max_dim}\n"
        "out = '/tmp/_ple_view_small.jpg'\n"
        "from PIL import Image\n"
        "im = Image.open(src).convert('RGB')\n"
        "im.thumbnail((max_dim, max_dim))\n"
        "im.save(out, 'JPEG', quality=85, optimize=True)\n"
        "print(f'{im.size[0]}x{im.size[1]}')\n"
    )
    res = await session.exec(f"python3 -c {json.dumps(py)}", timeout_sec=60)
    if res["exit_code"] != 0:
      return f"error: image {path} is too large ({len(data)} bytes) and resize failed: {res['output']}"
    data = await session.read_file("/tmp/_ple_view_small.jpg")
    mime = "image/jpeg"
  else:
    ext = posixpath.splitext(target)[1].lower()
    mime = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }.get(ext, "image/png")

  b64 = base64.b64encode(data).decode("ascii")
  pending_images.append((label, f"data:{mime};base64,{b64}"))
  return f"Loaded image {label} ({len(data)} bytes); attached in the next message for visual inspection."


async def handle_render_pdf(
    session: taskbridge.Session,
    pending_images: list[tuple[str, str]],
    path: str,
    page: int = 1,
    dpi: int = 180,
    crop: list[float] | None = None,
) -> str:
  """Renders a PDF page inside the task container and queues it for viewing."""
  full_path = _resolve(session.workdir, path)
  page = max(1, int(page or 1))
  dpi = max(72, min(int(dpi or 180), 350))
  crop_json = json.dumps([float(v) for v in crop]) if (crop and len(crop) == 4) else "None"

  py = f"""
import os, subprocess, sys
src = {full_path!r}
page = {page}
dpi = {dpi}
crop = {crop_json}
out = '/tmp/_ple_pdf_page.png'
if not os.path.exists(src):
    print('MISSING_FILE', file=sys.stderr)
    sys.exit(2)
rendered = False
total_pages = None
try:
    import fitz
    doc = fitz.open(src)
    total_pages = len(doc)
    if page > total_pages:
        print(f'PAGE_OUT_OF_RANGE: requested {{page}}, total {{total_pages}}', file=sys.stderr)
        sys.exit(3)
    p = doc[page - 1]
    clip = None
    if crop:
        r = p.rect
        x0, y0, x1, y1 = [max(0.0, min(1.0, float(v))) for v in crop]
        clip = fitz.Rect(r.x0 + x0*r.width, r.y0 + y0*r.height, r.x0 + x1*r.width, r.y0 + y1*r.height)
    pix = p.get_pixmap(dpi=dpi, clip=clip)
    pix.save(out)
    rendered = True
    print(f'pages={{total_pages}} size={{pix.width}}x{{pix.height}}')
except Exception as e_fitz:
    pass
if not rendered:
    prefix = '/tmp/_ple_pdftoppm'
    cmd = ['pdftoppm', '-png', '-r', str(dpi), '-f', str(page), '-l', str(page), '-singlefile', src, prefix]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print('RENDER_FAILED: ' + (r.stderr or r.stdout), file=sys.stderr)
        sys.exit(4)
    raw = prefix + '.png'
    if crop:
        from PIL import Image
        im = Image.open(raw)
        w, h = im.size
        x0, y0, x1, y1 = [max(0.0, min(1.0, float(v))) for v in crop]
        im = im.crop((int(x0*w), int(y0*h), max(int(x0*w)+1, int(x1*w)), max(int(y0*h)+1, int(y1*h))))
        im.save(out, 'PNG')
        print(f'size={{im.size[0]}}x{{im.size[1]}}')
    else:
        os.replace(raw, out)
        print('rendered=pdftoppm')
"""
  res = await session.exec(f"python3 -c {json.dumps(py)}", timeout_sec=90)
  if res["exit_code"] != 0:
    return f"error: render_pdf failed for {path} page {page}: {res['output']}"
  meta = res["output"].strip()
  result = await handle_view_image(
      session,
      pending_images,
      "/tmp/_ple_pdf_page.png",
      crop=None,
      max_dim=2048,
  )
  return f"Rendered {path} page {page} (dpi={dpi}, {meta}). {result}"
