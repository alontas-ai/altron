# Benchmark #20 — CLBG Classic Algorithm: 10M Prime Sieve of Eratosthenes

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Run the classic **Sieve of Eratosthenes** up to `N = 10,000,000` (exact known prime count: **`664,579`**) comparing ALTRON Engine v74.0 (`cap [no_net, no_fs, no_exec]`), C99 (`gcc -O3 -march=native`), and slice-optimized Python 3 (`bytearray` C-level slice assignment).

## Live Verified Results (Windows 11 x64, Exact `664,579` Primes)

| Implementation | Time (N = 10,000,000) | Primes Found | Relative Speed vs. Python |
| --- | ---: | ---: | ---: |
| **C99** (`gcc -std=c99 -O3 -march=native`) | **37.35 ms (`37,352 µs`)** | `664,579` | 3.40x faster |
| **ALTRON Engine v74.0** (`cap [no_net, no_fs, no_exec]`) | **110.23 ms (`110,234 µs`)** | `664,579` | **1.15x faster** |
| **Python 3** (C-level `bytearray` slice sieve) | 127.05 ms (`127,050 µs`) | `664,579` | 1.0x (baseline) |

## Honest Analysis
- All three toolchains produce the exact mathematically verified prime count **`664,579`**.
- ALTRON v74.0 beats slice-optimized Python 3 (`110.23 ms` vs `127.05 ms`) inside a `cap [no_net, no_fs, no_exec]` sealed binary, while `gcc -O3 -march=native` (`37.35 ms`) leads by ~2.95x on tight byte-array strided marking loops.
