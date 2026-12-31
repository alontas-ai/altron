#!/usr/bin/env python3
"""Benchmark #03: Python 3 AWS Lambda / AI-Agent Guardrail Sidecar."""
import sys, time

PATH = sys.argv[1] if len(sys.argv) > 1 else "prompts_100k.txt"
t0 = time.perf_counter()

allowed = 0
blocked = 0
total = 0

with open(PATH, "rb") as f:
    for line in f:
        total += 1
        if (b"AWS_SECRET" in line) or (b"rm -rf" in line) or (b"| bash" in line):
            blocked += 1
        else:
            allowed += 1

elapsed_ms = (time.perf_counter() - t0) * 1000.0
print("Python 3 Guardrail Sidecar")
print(f"  Requests : {total}")
print(f"  Allowed  : {allowed}")
print(f"  Blocked  : {blocked}")
print(f"  Time     : {elapsed_ms:.2f} ms")
