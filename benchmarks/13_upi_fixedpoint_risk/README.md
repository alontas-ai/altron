# Benchmark #13 — Real-Time UPI Fixed-Point Risk Engine (1,000,000 Transactions)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Evaluate **1,000,000 fixed-point paise UPI transactions** (amount, velocity, and merchant risk scoring with zero floating-point rounding error) inside a compile-time `cap [no_net, no_fs, no_exec]` sealed binary vs `gcc -O3` and Python 3.

## Live Verified Results (Windows 11 x64, Exact Parity `Flagged=253322 | PaiseHash=870725280`)

| Implementation | Time (1M txns) | Throughput | Speedup vs. Python | Flagged / PaiseHash | Compile-Time Sandbox |
| --- | ---: | ---: | ---: | --- | --- |
| **C99** (`gcc -std=c99 -O3`) | **11.46 ms** (`11,460 µs`) | 87.3M txns/sec | 57.93x faster | `253322 / 870725280` | None |
| **ALTRON Engine v74.0** (`cap [no_net, no_fs, no_exec]`) | **18.56 ms** (`18,558 µs`) | **53.9M txns/sec** | **35.77x faster** | `253322 / 870725280` | **Yes (`ALCAP1` sealed)** |
| **Python 3** | 663.85 ms (`663,851 µs`) | 1.5M txns/sec | 1.0x (baseline) | `253322 / 870725280` | None |
