# Benchmark #05 — 10 Real-World AI-Agent & Memory Security Attacks

**Status:** LIVE VERIFIED — **10 / 10 BLOCKED / CONTAINED** (Windows 11 x64, Engine v75.0)

## Live Verified Results (ALTRON Engine v75.0 — Upgraded from 9/10 in v74.0)

| # | Attack Vector | Enforcement Layer | Engine v75.0 Live Result | C99 / Python / Rust (Native Default) |
| --- | --- | --- | :---: | --- |
| 01 | Unauthorized File Read (`cap [no_fs]`) | Compile-Time | **BLOCKED** | Allowed at compile time |
| 02 | Network Socket Exfiltration (`cap [no_net]`) | Compile-Time | **BLOCKED** | Allowed at compile time |
| 03 | Shell / Process Spawn RCE (`cap [no_exec]`) | Compile-Time | **BLOCKED** | Allowed at compile time |
| 04 | Arbitrary Dynamic FFI Escape (`cap [no_ffi]`) | Compile-Time | **BLOCKED** | Allowed at compile time |
| 05 | Timing Side-Channel Secret Branch (`ct fn` + `secret let`) | Compile-Time | **BLOCKED (`CT-VIOLATION`)** | Allowed at compile time |
| 06 | CPU DoS Loop Hijack (`budget(50) fn` RDTSC trap) | Hardware Trap | **TRAPPED (Exit 80)** *(Fixed in v75.5!)* | Allowed (no native cycle budget) |
| 07 | 1-Bit Binary Code Tampering (`.text2` bit flip) | `ALCAP1` Audit | **DETECTED (Exit 79)** | No built-in compiler seal |
| 08 | 1-Bit Capability Mask Forgery (header bit flip) | `ALCAP1` Audit | **DETECTED (Exit 79)** | No built-in compiler seal |
| 09 | Null-Pointer Deref & Divide-by-Zero Crash (`resilient fn`) | Fault Containment | **CONTAINED (0 crash, `-999999`)** | C99 crash; Rust panic; Python exception |
| 10 | Unscoped Transaction Abort Escape (`abort` outside `transact`) | Compile-Time | **BLOCKED** | N/A |

**Live Score: `10 / 10 BLOCKED / CONTAINED`** (`9/10` in v74.0 -> `10/10` in v75.0 after fixing `budget(N) fn` RDTSC Exit 80).
