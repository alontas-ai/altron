# Benchmark #10 — 1BRC-Style 10M-Row Columnar Telemetry Scan (160 MB)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Scan **10,000,000 binary telemetry records** (`160 MB`, 16-byte `(station: i64, temp: f64)` rows) to compute exact global `Min`, `Max`, and `Mean` using ALTRON Engine v74.0's `mmap_open_huge` + **Dual-Bank XMM-Native `f64`** (`f64_min` / `f64_max`) vs `gcc -std=c99 -O3 -march=native`.

## Live Verified Results (Windows 11 x64)

| Implementation | Scan Time (160 MB / 10M rows) | Throughput | Min | Max | Mean (6-decimal parity) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **C99** (`gcc -O3 -march=native`, `MapViewOfFile`) | **90.36 ms** | **1.77 GB/s** | `-20.00` | `61.91` | `20.953775` |
| **ALTRON Engine v74.0** (`mmap_open_huge` + Dual-Bank XMM, warm) | **105.46 ms** (`105,461 µs`) | **1.52 GB/s** | `-20.000000` | `61.910000` | `20.953775` |

## Honest Analysis
- **Within 1.17x of `gcc -O3 -march=native` with 0% LLVM:** ALTRON v74.0 sustains **1.52 GB/s** (`105.46 ms` warm, `112.92 ms` cold) against GCC's `-O3 -march=native` (`90.36 ms`, `1.77 GB/s`), matching `Min`, `Max`, and `Mean` (`20.953775`) to 6 decimal places.
