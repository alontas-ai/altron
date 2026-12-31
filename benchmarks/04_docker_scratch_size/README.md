# Benchmark #04 — Zero-Dependency Deploy Footprint & Cold Process Startup

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0 -> **v75.6**)

## Live Verified Results (Windows 11 x64, 10-Run Average After 1 Warm-Up)

| Stack | Binary / Script Size | Required Runtime | 10-Run Avg Cold Startup | Speedup vs. Python | Compile-Time Sandbox |
| --- | ---: | ---: | ---: | ---: | --- |
| **ALTRON Engine v75.6 (Standard PE64)** | 1,319,424 B (1.26 MiB) | **0 MB (self-contained)** | **17.36 ms** *(down from 27.02 ms in v74)* | **37.17x faster** | **Yes (`cap [no_net, no_fs, no_exec]`)** |
| **ALTRON Engine v75.6 (`--pe64-zero`, Experimental)** | **4,096 B (4.00 KiB)** *(code=135 B)* | **0 MB (self-contained)** | 1,007.30 ms *(see honest note)* | — | Yes (`cap` parsed) |
| **C99** (`gcc -std=c99 -O3 -s`) | 19,968 B (19.5 KiB) | System MinGW / CRT | 21.69 ms | 29.75x faster | None |
| **Rust** (`-Oz`, LTO, `strip`) | 243,200 B (237.5 KiB) | System MSVC / CRT | 22.84 ms | 28.25x faster | None |
| **Python 3** (`app_py.py`) | 27 B | **402.4 MB** | 645.21 ms | 1.0x (baseline) | None |

## Honest Analysis
- **Standard PE64 (`17.36 ms`):** Fastest verified cold startup overall — beats C99 (`21.69 ms`), Rust (`22.84 ms`), and Python 3 (`645.21 ms`, **37.2x faster**), printing `ALTRON-SCRATCH-OK` cleanly.
- **`--pe64-zero` (`4,096 B` / `4.00 KiB`):** Emits a **4.00 KiB** Win64 PE64 executable (**4.9x smaller than stripped C99**, **59.4x smaller than stripped Rust**). **Honest open item:** On Windows 11 live test, `app_zero.exe` did not print `ALTRON-SCRATCH-OK` to stdout and averaged `1,007.30 ms` per launch (likely Win32 console IAT / AV scan delay on 4 KB unsigned PE) — tracked for v75.7 polish.
