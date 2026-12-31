# Benchmark #04 — Zero-Dependency Deploy Footprint & Cold Process Startup

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0 -> **v75.0**)

## Live Verified Results (Windows 11 x64, 10-Run Average After 1 Warm-Up)

| Stack | Binary / Script Size | Required Runtime | 10-Run Avg Cold Startup | Speedup vs. Python | Compile-Time Sandbox |
| --- | ---: | ---: | ---: | ---: | --- |
| **ALTRON Engine v75.0** | 1,319,424 B (1.26 MiB) | **0 MB (self-contained)** | **17.36 ms** (down from 27.02 ms in v74) | **37.17x faster** | **Yes (`cap [no_net, no_fs, no_exec]`)** |
| **C99** (`gcc -std=c99 -O3 -s`) | **19,968 B (19.5 KiB)** | System MinGW / CRT | 21.69 ms | 29.75x faster | None |
| **Rust** (`-Oz`, LTO, `strip`) | 243,200 B (237.5 KiB) | System MSVC / CRT | 22.84 ms | 28.25x faster | None |
| **Python 3** (`app_py.py`) | 27 B | **402.4 MB** | 645.21 ms | 1.0x (baseline) | None |

## Key Findings
- **Fastest Cold Startup Overall:** Engine v75.0 drops 10-run average cold startup from `27.02 ms` -> **`17.36 ms`**, beating C99 (`21.69 ms`), Rust (`22.84 ms`), and Python 3 (`645.21 ms`, **37.2x faster**).
- **Honest Trade-Off:** Win64 PE64 binary size remains `1.26 MiB` (bundled runtime header) vs stripped C99 `19.5 KiB` and Rust `237.5 KiB` (on Linux ELF64 `#19`, ALTRON already emits `8.03 KiB`).
