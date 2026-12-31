# Benchmark #02 — Cold Compile Speed (50-Function Native Workload)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Measure clean **cold compile latency** and verify **bit-exact numerical output** across a 50-function deterministic arithmetic workload compiled to native x86-64 machine code with zero incremental cache.

## Live Verified Results (Windows 11 x64)

| Toolchain | Cold Compile Time | Relative Compile Speed | Output Binary Size | Output Checksum | Parity |
| --- | ---: | ---: | ---: | ---: | :---: |
| **ALTRON Engine v74.0** (`altrc_v74_0.exe`) | **88.13 ms** | **1.0x (Fastest)** | 1,319,424 B (1.26 MiB, self-contained) | `938640268` | Exact |
| **C99** (`gcc -std=c99 -O3`) | 1,172.80 ms | 13.3x slower | 66,941 B (dynamically linked) | `938640268` | Exact |
| **Rust** (`cargo build --release`, LTO) | 6,222.36 ms | 70.6x slower | 348,896 B | `938640268` | Exact |

## Honest Analysis
- **Where ALTRON wins decisively:** Cold compilation completes in **88.13 ms** — **13.3x faster than GCC `-O3`** and **70.6x faster than Rust `--release` (LTO)** — with **0% LLVM**, zero external linker, and zero runtime dependencies.
- **Where C99 / Rust win:** Output binary size on Windows is smaller for dynamically linked GCC (`66.9 KB`) and Rust (`348.9 KB`) because ALTRON v74.0 currently bundles its full fixed-layout self-contained runtime header (`1.26 MiB`) into every emitted PE executable (addressed further in Benchmark #04 & #19).

## Files
- `bench_compile.altr` — 50-function ALTRON v74.0 native source
- `bench_compile.c` — Equivalent C99 source
- `bench_rust/` — Equivalent Rust crate (`opt-level = 3`, `lto = true`, `codegen-units = 1`)

## Reproducing Locally (PowerShell)
```powershell
# ALTRON v74.0
Measure-Command { altrc_v74_0.exe bench_compile.altr -o bench_altr.bin }
Move-Item -Force bench_altr.bin bench_altr.exe
.\bench_altr.exe

# C99
Measure-Command { gcc -std=c99 -O3 bench_compile.c -o bench_c.exe }
.\bench_c.exe

# Rust
Push-Location bench_rust
cargo clean
Measure-Command { cargo build --release }
.\target\release\bench_compile_rust.exe
Pop-Location
```
