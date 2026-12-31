# Benchmark #04 — Zero-Dependency Deploy Footprint & Cold Process Startup

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Compare total **self-contained deployable footprint** (binary + required runtime) and **10-run average cold process startup latency** (after 1 warm-up) across ALTRON Engine v74.0 (`0% libc`, `0% LLVM`, `cap [no_net, no_fs, no_exec]` sealed), C99 (`gcc -O3 -s`), Rust (`-Oz`, LTO, `strip = true`), and Python 3.

## Live Verified Results (Windows 11 x64)

| Stack | Binary / Script Size | Required Runtime Footprint | 10-Run Avg Cold Startup | Relative Startup vs. Python | Compile-Time Sandbox |
| --- | ---: | ---: | ---: | ---: | --- |
| **ALTRON Engine v74.0** (`app_altron.altr`) | 1,319,424 B (1.26 MiB) | **0 MB (self-contained)** | **27.02 ms** | **23.88x faster** | **Yes (`cap [no_net, no_fs, no_exec]`)** |
| **C99** (`gcc -std=c99 -O3 -s`) | **19,968 B (19.5 KiB)** | System MinGW / CRT | **21.69 ms** | 29.75x faster | None |
| **Rust** (`-Oz`, LTO, `strip`) | 243,200 B (237.5 KiB) | System MSVC / CRT | 22.84 ms | 28.25x faster | None |
| **Python 3** (`app_py.py`) | 27 B | **402.4 MB** (local Python runtime) | 645.21 ms | 1.0x (baseline) | None |

## Honest Analysis
- **vs. Python 3 (Docker / Serverless AI microservices):** Shipping a Python microservice requires hundreds of megabytes of interpreter + stdlib (`402.4 MB` on this test machine) and incurs **645.21 ms** cold process startup. ALTRON v74.0 ships as a single **1.26 MiB** self-contained binary with **0 MB** external runtime and starts in **27.02 ms** (**23.9x faster**).
- **vs. C99 & Rust:** Stripped C99 (`19.5 KiB`, `21.69 ms`) and size-optimized Rust (`237.5 KiB`, `22.84 ms`) produce smaller Windows binaries and start ~4–5 ms faster because ALTRON v74.0 embeds its fixed-size self-contained runtime header (`1.26 MiB`) and `ALCAP1` capability seal in every executable.

## Files
- `app_altron.altr` — Minimal `cap [no_net, no_fs, no_exec]` ALTRON binary
- `app_c.c` — Minimal C99 binary
- `app_rust/` — Minimal size-optimized (`opt-level = "z"`, LTO, stripped) Rust crate
- `app_py.py` — Minimal Python 3 script
