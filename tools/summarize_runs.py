"""Summarize the junit xml files written by tools/loop_suite.py.

Usage (from the project folder):
    uv run python tools/summarize_runs.py [output folder]

Prints how often each test passed / failed / errored, and for every test whose
result changed between runs, the runs that differ from its usual result and why.
"""
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ANSI = re.compile(r"\x1b\[[0-9;]*m|#x1B\[[0-9;]*m")


def reason(node):
    """First failed check, or the error message, as one short line."""
    text = ANSI.sub("", node.text or "")
    for line in text.splitlines():
        if line.strip().startswith("FAILURE"):
            return line.strip()[:120]
    return ANSI.sub("", node.get("message") or "").strip()[:120]


folder = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJECT / "reports" / "loop_runs"
runs = sorted(folder.glob("*.xml"))
if not runs:
    sys.exit(f"no xml files in {folder}")

counts = defaultdict(Counter)
results = defaultdict(dict)  # test -> run -> (outcome, reason)
for f in runs:
    for tc in ET.parse(f).getroot().iter("testcase"):
        name = f"{tc.get('classname').split('.')[-1]}::{tc.get('name')}"
        failure, error = tc.find("failure"), tc.find("error")
        if failure is not None:
            outcome, why = "failed", reason(failure)
        elif error is not None:
            outcome, why = "error", reason(error)
        elif tc.find("skipped") is not None:
            outcome, why = "skipped", ""
        else:
            outcome, why = "passed", ""
        counts[name][outcome] += 1
        results[name][f.stem] = (outcome, why)

width = max(len(name) for name in counts)
print(f"runs: {len(runs)}\n")
print(f"{'test':{width}}  pass  fail  err")
for name, c in counts.items():
    print(f"{name:{width}}  {c['passed']:4}  {c['failed']:4}  {c['error']:3}")

unstable = [name for name, c in counts.items() if len(c) > 1]
if unstable:
    print("\nResult changed between runs (runs that differ from the usual result):")
    for name in unstable:
        usual = counts[name].most_common(1)[0][0]
        print(f"\n{name}  (usually {usual})")
        for run, (outcome, why) in results[name].items():
            if outcome != usual:
                print(f"   {run}: {outcome} {why}".rstrip())
