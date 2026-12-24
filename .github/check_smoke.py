"""Reads the report a built program writes with --smoke (see smoke_test in CHD_Manager.pyw) and fails unless it is the right
version, its test conversion (a small ISO to CHD with the bundled chdman, verified) worked and, in the AppImage, drag and drop
loads. Used by the release workflow."""
import json
import sys

report_file, version = sys.argv[1], sys.argv[2]
try:
    r = json.load(open(report_file, encoding="utf-8"))
except (OSError, ValueError) as e:
    sys.exit(f"No self-check report ({e}): the program didn't start or didn't finish.")
print(json.dumps(r, indent=2))
problems = []
if r.get("error"):
    problems.append("it raised an error")
if r.get("app_version") != version:
    problems.append(f"it says it is {r.get('app_version')}, not {version}")
if r.get("status") != "Done" or not r.get("chd_made"):
    problems.append(f"the test conversion didn't finish (status {r.get('status')!r}, CHD made: {r.get('chd_made')})")
if "drag_drop" in r and not r["drag_drop"]:       # (only the AppImage reports it)
    problems.append(f"drag and drop (tkdnd) didn't load: {r.get('drag_drop_error')}")
if problems:
    sys.exit("Self-check failed: " + "; ".join(problems))
print("Self-check passed.")
