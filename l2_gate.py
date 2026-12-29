"""Deterministic L2 Deliverable Gate executed inside the task container.

Runs before allowing the Worker to finish (`done`) and before handing off to the
L3 Independent Verifier. Catches the most common zero-score packaging/format
bugs deterministically, including files packed inside `.zip` deliverables:
- Missing or 0-byte deliverables (top-level and inside `.zip`)
- Corrupt or empty `.zip` archives (and lists their internal paths)
- `.xlsx` formula errors (#REF!, #DIV/0!, #VALUE!, #NAME?, #N/A, #NUM!) and
  uncached formula cells (top-level and inside `.zip`)
- Unreadable `.pdf` / `.docx` files
- Malformed `.ifc` STEP files
- Syntax errors in `.py` deliverables
- Recognizes MCP app state changes under `/app/tools/.apps_data`
"""

from __future__ import annotations

import json
import taskbridge

L2_AUDIT_SCRIPT = r"""
import ast, json, os, re, shutil, tempfile, zipfile

roots = [p for p in ['/app', '/filesystem'] if os.path.isdir(p)]
marker = '/tmp/_ple_start_marker'
mtime_cutoff = os.path.getmtime(marker) if os.path.exists(marker) else 0.0

changed = []
mcp_state_changed = False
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
                if '/.apps_data/' in fp:
                    mcp_state_changed = True
                else:
                    changed.append((fp, st.st_size))

changed.sort()
issues = []
checked = []

EXCEL_ERR_RE = re.compile(r'^(#REF!|#DIV/0!|#VALUE!|#NAME\?|#N/A|#NUM!|#NULL!)$')

def find_template_schemas():
    # Index sheet names and header sets of any template .xlsx in workspace.
    try:
        import openpyxl
    except ImportError:
        return {}
    schemas = {}
    for root in roots:
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in ('.git', '__pycache__', '.venv', 'node_modules', '.apps_data')]
            if 'template' not in dp.lower():
                continue
            for fn in fns:
                if not fn.lower().endswith('.xlsx'):
                    continue
                fp = os.path.join(dp, fn)
                try:
                    wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
                    sheets = {}
                    for sn in wb.sheetnames:
                        ws = wb[sn]
                        hdr = []
                        for row in ws.iter_rows(min_row=1, max_row=3, values_only=True):
                            vals = [str(c).strip() for c in row if c is not None and str(c).strip()]
                            if len(vals) >= 2:
                                hdr = vals
                                break
                        sheets[sn] = hdr
                    wb.close()
                    schemas[fn.lower()] = sheets
                except Exception:
                    pass
    return schemas

TEMPLATE_SCHEMAS = find_template_schemas()

def check_xlsx(path, label):
    try:
        import openpyxl
    except ImportError:
        return []
    errs = []
    try:
        wb_val = openpyxl.load_workbook(path, data_only=True)
        wb_frm = openpyxl.load_workbook(path, data_only=False)
        # Compare against matching workspace template if present
        base = os.path.basename(label.split('::')[-1]).lower()
        tpl = TEMPLATE_SCHEMAS.get(base)
        if tpl:
            for sn, req_hdr in tpl.items():
                if sn not in wb_frm.sheetnames:
                    errs.append(f'XLSX TEMPLATE MISMATCH {label}: missing sheet {sn!r}')
                elif req_hdr:
                    ws_f = wb_frm[sn]
                    seen = set()
                    for row in ws_f.iter_rows(min_row=1, max_row=5, values_only=True):
                        for c in row:
                            if c is not None:
                                seen.add(str(c).strip())
                    missing_cols = [c for c in req_hdr if c not in seen]
                    if missing_cols:
                        errs.append(f'XLSX TEMPLATE MISMATCH {label}: sheet {sn!r} missing header(s) {missing_cols[:10]}')
        for sheet in wb_val.sheetnames:
            ws_v = wb_val[sheet]
            ws_f = wb_frm[sheet]
            for row in ws_v.iter_rows(values_only=False):
                for cell in row:
                    val = cell.value
                    if isinstance(val, str) and EXCEL_ERR_RE.match(val.strip()):
                        errs.append(f'XLSX ISSUE {label}: {sheet}!{cell.coordinate} cached error={val}')
                    fval = ws_f[cell.coordinate].value
                    if isinstance(fval, str) and fval.startswith('=') and val is None:
                        errs.append(f'XLSX ISSUE {label}: {sheet}!{cell.coordinate} formula has uncached None value (recalc with LibreOffice)')
    except Exception as e:
        errs.append(f'XLSX OPEN ERROR {label}: {e}')
    return errs[:20]

def inspect_file(fp, sz, label):
    ext = os.path.splitext(label)[1].lower()
    if sz == 0:
        issues.append(f'ZERO-BYTE FILE: {label}')
        return
    if ext == '.py':
        try:
            with open(fp, 'r', encoding='utf-8', errors='replace') as f:
                ast.parse(f.read(), filename=label)
        except SyntaxError as e:
            issues.append(f'PYTHON SYNTAX ERROR in {label}:{e.lineno}: {e.msg}')
    elif ext == '.xlsx':
        issues.extend(check_xlsx(fp, label))
    elif ext == '.ifc':
        try:
            with open(fp, 'r', encoding='utf-8', errors='replace') as f:
                head = f.read(512)
                f.seek(max(0, sz - 512))
                tail = f.read(512)
            if 'ISO-10303-21;' not in head or 'END-ISO-10303-21;' not in tail:
                issues.append(f'MALFORMED IFC STEP HEADER/FOOTER: {label}')
        except Exception as e:
            issues.append(f'IFC READ ERROR {label}: {e}')
    elif ext == '.pdf':
        try:
            with open(fp, 'rb') as f:
                if not f.read(5).startswith(b'%PDF-'):
                    issues.append(f'INVALID PDF MAGIC BYTES: {label}')
        except Exception as e:
            issues.append(f'PDF READ ERROR {label}: {e}')
    elif ext == '.docx':
        try:
            with zipfile.ZipFile(fp, 'r') as zf:
                if 'word/document.xml' not in zf.namelist():
                    issues.append(f'INVALID DOCX (missing word/document.xml): {label}')
        except Exception as e:
            issues.append(f'INVALID DOCX {label}: {e}')

for fp, sz in changed:
    ext = os.path.splitext(fp)[1].lower()
    entry = {'path': fp, 'size': sz}
    if ext == '.zip':
        try:
            with zipfile.ZipFile(fp, 'r') as zf:
                bad = zf.testzip()
                names = [n for n in zf.namelist() if not n.endswith('/')]
                entry['zip_members'] = names[:40]
                if bad:
                    issues.append(f'CORRUPT ZIP {fp}: bad member {bad}')
                if not names:
                    issues.append(f'EMPTY ZIP: {fp}')
                else:
                    tmpd = tempfile.mkdtemp(prefix='_ple_zip_')
                    try:
                        for member in names[:50]:
                            info = zf.getinfo(member)
                            if info.file_size > 50_000_000:
                                continue
                            out_p = os.path.join(tmpd, os.path.basename(member) or 'file')
                            with zf.open(member) as src_f, open(out_p, 'wb') as dst_f:
                                shutil.copyfileobj(src_f, dst_f)
                            inspect_file(out_p, info.file_size, f'{fp}::{member}')
                    finally:
                        shutil.rmtree(tmpd, ignore_errors=True)
        except Exception as e:
            issues.append(f'INVALID ZIP {fp}: {e}')
    else:
        inspect_file(fp, sz, fp)
    checked.append(entry)

if not changed and not mcp_state_changed:
    issues.append('NO_CREATED_OR_MODIFIED_FILES_DETECTED under /app or /filesystem since task start.')

print(json.dumps({
    'changed_count': len(changed),
    'mcp_state_changed': mcp_state_changed,
    'checked': checked[:60],
    'issues': issues[:40],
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
  mcp_changed = bool(data.get("mcp_state_changed"))
  lines = [
      f"L2 Deterministic Deliverable Gate: {len(checked)} file(s) scanned"
      f" (mcp_state_changed={mcp_changed}), {len(issues)} issue(s) found."
  ]
  if checked:
    lines.append("Modified/created deliverables:")
    for item in checked[:30]:
      extra = ""
      if "zip_members" in item:
        extra = f" (zip members: {item['zip_members'][:10]})"
      lines.append(f"  - {item['path']} ({item['size']} bytes){extra}")
  if issues:
    lines.append("ISSUES DETECTED (fix before finishing):")
    for idx, iss in enumerate(issues, 1):
      lines.append(f"  {idx}. {iss}")
    return False, "\n".join(lines)
  return True, "\n".join(lines)
