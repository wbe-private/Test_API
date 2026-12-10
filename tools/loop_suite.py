"""Run the whole test suite again and again for a given time.

Usage (from the project folder):
    uv run python tools/loop_suite.py [minutes] [output folder]

minutes        how long to start new runs, default 60
output folder  where each run's junit xml is saved, default reports/loop_runs

A run that has started is always allowed to finish; no new run starts after the time is up.
"""
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent

minutes = float(sys.argv[1]) if len(sys.argv) > 1 else 60
out = Path(sys.argv[2]) if len(sys.argv) > 2 else PROJECT / "reports" / "loop_runs"
out.mkdir(parents=True, exist_ok=True)

end = time.time() + minutes * 60
run = 0
while time.time() < end:
    run += 1
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    xml = out / f"run{run:03d}_{stamp}.xml"
    start = time.time()
    subprocess.run(
        ["uv", "run", "pytest", "-q", "-p", "no:html", "-p", "no:cacheprovider",
         "--override-ini", "addopts=", f"--junitxml={xml}"],
        cwd=PROJECT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"run {run} started {stamp} took {time.time() - start:.0f}s", flush=True)
print(f"done: {run} runs, results in {out}", flush=True)
