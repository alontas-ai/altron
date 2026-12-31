# Benchmark #15 — Constant-Time Cryptographic Token Verification (`ct fn` + `secret let`, 1M Checks)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Benchmark **1,000,000 constant-time token verifications** (`500,000` matching + `500,000` mismatching) using ALTRON Engine v74.0's compiler-enforced `ct fn`, `secret let`, and branchless `ct_select` (which rejects secret-dependent branches at compile time with `CT-VIOLATION`) vs Python 3 `hmac.compare_digest`.

## Live Verified Results (Windows 11 x64)

| Implementation | Match (500K) | Mismatch (500K) | Total (1M checks) | Timing Ratio (Max/Min) | Compiler-Enforced CT |
| --- | ---: | ---: | ---: | ---: | --- |
| **ALTRON Engine v74.0** (`ct fn` + `secret let` + `ct_select`) | **47.02 ms** (`500000` hits) | **51.95 ms** (`0` hits) | **98.96 ms** | **1.10x (flat)** | **Yes (`CT-VIOLATION` checked)** |
| **Python 3** (`hmac.compare_digest`) | 74.82 ms (`500000` hits) | 38.77 ms (`0` hits) | 113.59 ms | 1.93x | Runtime library only |
