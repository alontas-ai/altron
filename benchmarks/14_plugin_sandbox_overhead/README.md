# Benchmark #14 — Koka Evidence-Passed Effect Handler Dispatch (10,000,000 Calls)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Measure the dispatch overhead of ALTRON Engine v74.0's **Evidence-Passed Effect System** (`eff_install` + `eff_call2`) across **10,000,000 sandboxed plugin invocations** vs Python 3 indirect plugin callbacks.

## Live Verified Results (Windows 11 x64)

| Implementation | 10M Calls Time | Latency per Dispatch | Throughput | Speedup vs. Python |
| --- | ---: | ---: | ---: | ---: |
| **ALTRON Engine v74.0** (`eff_install` / `eff_call2`) | **72.50 ms** (`72,502 µs`) | **7.25 ns/call** | **137.9M calls/sec** | **42.06x faster** |
| **Python 3** (1M measured `304.92 ms`, 10M est.) | ~3,049.19 ms | ~304.9 ns/call | 3.28M calls/sec | 1.0x (baseline) |

- **ALTRON 10M Accumulator Checksum:** `990212224` (`0` errors, zero heap allocations).
