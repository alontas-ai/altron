# Benchmark #13 — Real-Time UPI Fixed-Point Risk Engine (1,000,000 Transactions)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0 -> **v75.0**)

## Live Verified Results (Windows 11 x64, Exact `Flagged=253322 | PaiseHash=870725280`)

| Implementation | Time (1M txns) | Throughput | Speedup vs. C99 `-O3` | Speedup vs. Python | Compile-Time Sandbox |
| --- | ---: | ---: | ---: | ---: | --- |
| **ALTRON Engine v75.0** (`cmovcc` + 5-GPR + Barrett `% 5000000`) | **2.97 ms** (`2,973 µs`) | **336.4M txns/sec** | **3.85x faster** | **223.3x faster** | **Yes (`ALCAP1` sealed)** |
| **C99** (`gcc -std=c99 -O3`) | 11.46 ms (`11,460 µs`) | 87.3M txns/sec | 1.0x (baseline) | 57.9x faster | None |
| **ALTRON Engine v74.0** (pre-optimizer baseline) | 18.56 ms (`18,558 µs`) | 53.9M txns/sec | 0.62x | 35.8x faster | Yes (`ALCAP1` sealed) |
| **Python 3** | 663.85 ms (`663,851 µs`) | 1.5M txns/sec | 0.02x | 1.0x | None |

## Key Takeaway
Engine v75.0 accelerated fixed-point UPI risk scoring by **6.24x** (`18.56 ms` -> **`2.97 ms`** = **336.4M txns/sec**), beating `gcc -std=c99 -O3` (`11.46 ms`) by **3.85x** and Python 3 by **223.3x** inside a `cap [no_net, no_fs, no_exec]` sealed binary.
