# Benchmark #08 — 1.58-Bit Ternary Edge AI MatVec (26.2M Ternary MACs)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Benchmark a pure-integer **1.58-bit ternary `{-1, 0, +1}` matrix-vector inference kernel** (`512 × 512 × 100` inferences = **26,214,400** ternary MAC operations, zero floating-point multiplies — the core BitNet b1.58 / ALTRON-Loop158 operation) inside a compile-time `cap [no_net, no_fs, no_exec]` sealed binary.

## Live Verified Results (Windows 11 x64)

| Implementation | Time (26.2M Ternary MACs) | Relative Speed vs. Python | Checksum | Compile-Time Sandbox |
| --- | ---: | ---: | ---: | --- |
| **C99** (`gcc -O3 -march=native`) | **192.87 ms** | 20.96x faster | `2145208148` | None |
| **ALTRON Engine v74.0** (`cap [no_net, no_fs, no_exec]`) | **353.00 ms** | **11.45x faster** | `2145208148` | **Yes (`ALCAP1` sealed)** |
| **Python 3** (10-rep measured `404.30 ms`, 100-rep est.) | ~4,042.99 ms | 1.0x (baseline) | `2147256098` (10-rep) | None |

## Honest Analysis
- **vs. Python 3:** ALTRON v74.0 runs **11.45x faster** natively with zero external ML framework (`0% PyTorch/NumPy`) and compile-time `cap [no_net, no_fs, no_exec]` isolation.
- **vs. C99 (`gcc -O3 -march=native`):** GCC auto-vectorizes the inner ternary loop to `192.87 ms` (~1.83x faster than ALTRON's scalar loop `353 ms`), while both produce the exact bit-identical checksum `2145208148`.
