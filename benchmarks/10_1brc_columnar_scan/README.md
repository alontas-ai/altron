# Benchmark #10 — 1BRC-Style 10M-Row Columnar Telemetry Scan (160 MB)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0 -> **v75.0**)

## Live Verified Results (Windows 11 x64, Exact `Min=-20.00 Max=61.91 Mean=20.953775`)

| Implementation | Scan Time (160 MB / 10M rows) | Throughput | Speedup vs. C99 `-O3` | Mean (6-decimal parity) |
| --- | ---: | ---: | ---: | ---: |
| **ALTRON Engine v75.0** (`mmap_open_huge` + 5-GPR + Dual-Bank XMM, warm) | **53.92 ms** (`53,919 µs`) | **2.97 GB/s** | **1.68x faster** | `20.953775` |
| **C99** (`gcc -std=c99 -O3 -march=native`, `MapViewOfFile`) | 90.36 ms | 1.77 GB/s | 1.0x (baseline) | `20.953775` |
| **ALTRON Engine v74.0** (pre-optimizer baseline, warm) | 105.46 ms (`105,461 µs`) | 1.52 GB/s | 0.86x | `20.953775` |

## Key Takeaway
Engine v75.0 nearly doubled scan throughput (`105.46 ms` -> **`53.92 ms`**, **2.97 GB/s**), beating `gcc -O3 -march=native` (`90.36 ms`) by **1.68x** with **0% LLVM** and exact 6-decimal mean parity (`20.953775`).
