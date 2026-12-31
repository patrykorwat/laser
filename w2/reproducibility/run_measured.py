#!/usr/bin/env python3
"""Run a script and report wall + CPU seconds of the child (for audit manifest metrics).
Usage: python3 run_measured.py <script> [args...]  -> exit code of child; prints
       "MEASURED wall=<s> cpu=<s>" on the last line of stdout."""
import resource
import subprocess
import sys
import time

t0 = time.time()
r = subprocess.run([sys.executable] + sys.argv[1:])
wall = time.time() - t0
cpu = resource.getrusage(resource.RUSAGE_CHILDREN)
cpu_s = cpu.ru_utime + cpu.ru_stime
print(f"MEASURED wall={wall:.1f} cpu={cpu_s:.1f}")
sys.exit(r.returncode)
