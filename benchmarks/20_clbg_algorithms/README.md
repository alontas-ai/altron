# Benchmark #20 — CLBG Classic Algorithm: 10M Prime Sieve of Eratosthenes

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0 -> **v75.0**)

## Live Verified Results (Windows 11 x64, Exact `664,579` Primes)

| Implementation | Time (N = 10,000,000) | Primes Found | Relative Speed vs. C99 `-O3` | Speedup vs. Python |
| --- | ---: | ---: | ---: | ---: |
| **C99** (`gcc -std=c99 -O3 -march=native`) | **37.35 ms** (`37,352 µs`) | `664,579` | 1.0x (baseline) | 3.40x faster |
| **ALTRON Engine v75.0** (5-GPR loop-weighted pinning) | **38.18 ms** (`38,181 µs`) | `664,579` | **1.02x (Virtual Tie!)** | **3.33x faster** |
| **ALTRON Engine v74.0** (pre-optimizer baseline) | 110.23 ms (`110,234 µs`) | `664,579` | 2.95x slower | 1.15x faster |
| **Python 3** (C-level `bytearray` slice sieve) | 127.05 ms (`127,050 µs`) | `664,579` | 3.40x slower | 1.0x |

## Key Takeaway
Loop-depth weighted 5-GPR pinning slashed 10M Prime Sieve runtime by **2.89x** (`110.23 ms` -> **`38.18 ms`**), reaching a **virtual tie (`1.02x`) with `gcc -O3 -march=native` (`37.35 ms`)** with **0% LLVM** and exact `664,579` prime count.
