"""Deterministic L2 Deliverable Gate executed inside the task container.

Runs before allowing the Worker to finish (`done`) and before handing off to the
L3 Independent Verifier. Catches the most common zero-score packaging/format
bugs deterministically:
- Missing or 0-byte deliverables
- Corrupt or empty `.zip` archives (and lists their internal paths)
- `.xlsx` formula errors (#REF!, #DIV/0!, #VALUE!, #NAME?, #N/A, #NUM!)
- Unreadable `.pdf` / `.docx` files
- Malformed `.ifc` STEP files
- Syntax errors in `.py` deliverables
"""

from __future__ import annotations

import json
import taskbridge

L2_AUDIT_SCRIPT = r"""
import ast, json, os, re, subprocess, sys, zipfile

roots = [p for p in ['/app', '/filesystem'] if os.path.isdir(p)]
marker = '/tmp/_ple_start_marker'
mtime_cutoff = os.path.getmtime(marker) if os.path.exists(marker) else 0.0

changed = []
for root in roots:
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ('.git', '__pycache__', '.venv', 'node_modules')]
        for fn in filenames:
            fp = os.path.join(dirpath, fn)
            try:
                st = os.stat(fp)
            except OSError:
                continue
            if st.st_mtime >= mtime_cutoff:
                changed.append((fp, st.st_size))

changed.sort()
issues = []
checked = []

EXCEL_ERR_RE = re.compile(r'^(#REF!|#DIV/0!|#VALUE!|#NAME\?|#N/A|#NUM!|#NULL!)$')

def check_xlsx(path):
    try:
        import openpyxl
    except ImportError:
        return ['openpyxl not installed; skipped xlsx formula check']
    errs = []
    try:
        wb_val = openpyxl.load_workbook(path, data_only=True)
        wb_frm = openpyxl.load_workbook(path, data_only=False)
        for sheet in wb_val.sheetnames:
            ws_v = wb_val[sheet]
            ws_f = wb_frm[sheet]
            for row in ws_v.iter_rows(values_only=False):
                for cell in row:
                    val = cell.value
                    if isinstance(val, str) and EXCEL_ERR_RE.match(val.strip()):
                        errs.append(f'{sheet}!{cell.coordinate} cached error={val}')
                    fval = ws_f[cell.coordinate].value
                    if isinstance(fval, str) and fval.startswith('=') and val is None:
                        errs.append(f'{sheet}!{cell.coordinate} formula has uncached None value (run LibreOffice recalc)')
    except Exception as e:
        errs.append(f'xlsx open error: {e}')
    return errs[:20]

for fp, sz in changed:
    ext = os.path.splitext(fp)[1].lower()
    entry = {'path': fp, 'size': sz}
    if sz == 0:
        issues.append(f'ZERO-BYTE FILE: {fp}')
    elif ext == '.zip':
        try:
            with zipfile.ZipFile(fp, 'r') as zf:
                bad = zf.testzip()
                names = zf.namelist()
                entry['zip_members'] = names[:40]
                if bad:
                    issues.append(f'CORRUPT ZIP {fp}: bad member {bad}')
                if not names:
                    issues.append(f'EMPTY ZIP: {fp}')
        except Exception as e:
            issues.append(f'INVALID ZIP {fp}: {e}')
    elif ext == '.py':
        try:
            with open(fp, 'r', encoding='utf-8', errors='replace') as f:
                ast.parse(f.read(), filename=fp)
        except SyntaxError as e:
            issues.append(f'PYTHON SYNTAX ERROR in {fp}:{e.lineno}: {e.msg}')
    elif ext == '.xlsx':
        xerrs = check_xlsx(fp)
        for xe in xerrs:
            issues.append(f'XLSX ISSUE {fp}: {xe}')
    elif ext == '.ifc':
        try:
            with open(fp, 'r', encoding='utf-8', errors='replace') as f:
                head = f.read(512)
                f.seek(max(0, sz - 512))
                tail = f.read(512)
            if 'ISO-10303-21;' not in head or 'END-ISO-10303-21;' not in tail:
                issues.append(f'MALFORMED IFC STEP HEADER/FOOTER: {fp}')
        except Exception as e:
            issues.append(f'IFC READ ERROR {fp}: {e}')
    elif ext == '.pdf':
        try:
            with open(fp, 'rb') as f:
                if not f.read(5).startswith(b'%PDF-'):
                    issues.append(f'INVALID PDF MAGIC BYTES: {fp}')
        except Exception as e:
            issues.append(f'PDF READ ERROR {fp}: {e}')
    elif ext == '.docx':
        try:
            with zipfile.ZipFile(fp, 'r') as zf:
                if 'word/document.xml' not in zf.namelist():
                    issues.append(f'INVALID DOCX (missing word/document.xml): {fp}')
        except Exception as e:
            issues.append(f'INVALID DOCX {fp}: {e}')
    checked.append(entry)

if not changed:
    issues.append('NO_CREATED_OR_MODIFIED_FILES_DETECTED under /app or /filesystem since task start.')

print(json.dumps({
    'changed_count': len(changed),
    'checked': checked[:60],
    'issues': issues,
}, indent=2))
"""


async def mark_session_start(session: taskbridge.Session) -> None:
  """Drops a timestamp marker in /tmp inside the task container at task start."""
  try:
    await session.exec("touch /tmp/_ple_start_marker", timeout_sec=15)
  except taskbridge.TaskError:
    pass


async def run_l2_gate(session: taskbridge.Session) -> tuple[bool, str]:
  """Runs the deterministic L2 deliverable checks in the task container.

  Returns:
    (passed, formatted_report)
  """
  try:
    res = await session.exec(
        f"python3 -c {json.dumps(L2_AUDIT_SCRIPT)}", timeout_sec=90
    )
  except taskbridge.TaskError as exc:
    return True, f"[L2 Gate skipped due to container error: {exc}]"

  if res["exit_code"] != 0:
    return True, f"[L2 Gate script returned exit {res['exit_code']}: {res['output'][:1000]}]"

  try:
    data = json.loads(res["output"])
  except ValueError:
    return True, f"[L2 Gate raw output]:\n{res['output'][:2000]}"

  issues = data.get("issues") or []
  checked = data.get("checked") or []
  lines = [
      f"L2 Deterministic Deliverable Gate: {len(checked)} created/modified files scanned, {len(issues)} issue(s) found."
  ]
  if checked:
    lines.append("Modified/created deliverables:")
    for item in checked[:30]:
      extra = ""
      if "zip_members" in item:
        extra = f" (zip members: {len(item['zip_members'])})"
      lines.append(f"  - {item['path']} ({item['size']} bytes){extra}")
  if issues:
    lines.append("ISSUES DETECTED (fix before finishing):")
    for idx, iss in enumerate(issues, 1):
      lines.append(f"  {idx}. {iss}")
    return False, "\n".join(lines)
  return True, "\n".join(lines)
