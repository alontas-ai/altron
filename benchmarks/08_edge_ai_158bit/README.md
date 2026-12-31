# Benchmark #08 — 1.58-Bit Ternary Edge AI MatVec (26.2M Ternary MACs)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0 -> **v75.0**)

## Live Verified Results (Windows 11 x64, Exact Checksum `2145208148`)

| Implementation | Time (26.2M Ternary MACs) | Speedup vs. C99 `-O3` | Speedup vs. Python | Checksum | Compile-Time Sandbox |
| --- | ---: | ---: | ---: | ---: | --- |
| **ALTRON Engine v75.0** (`cmovcc` + 5-GPR + Barrett `% 3`) | **34.00 ms** *(10.38x faster than v74!)* | **5.67x faster** | **118.9x faster** | `2145208148` | **Yes (`ALCAP1` sealed)** |
| **C99** (`gcc -std=c99 -O3 -march=native`) | 192.87 ms | 1.0x (baseline) | 20.96x faster | `2145208148` | None |
| **ALTRON Engine v74.0** (pre-optimizer baseline) | 353.00 ms | 0.55x | 11.45x faster | `2145208148` | Yes (`ALCAP1` sealed) |
| **Python 3** (10-rep `404.30 ms`, 100-rep est.) | ~4,042.99 ms | 0.05x | 1.0x | `2147256098` (10-rep) | None |

## Key Takeaway
Engine v75.0's branchless `cmovcc` lowering + 5-GPR loop-weighted register pinning eliminated ternary branch mispredictions, slashing runtime from `353 ms` -> **`34 ms`** (**10.38x faster than v74.0**, **5.67x faster than `gcc -O3 -march=native`**) with bit-exact checksum `2145208148`.
