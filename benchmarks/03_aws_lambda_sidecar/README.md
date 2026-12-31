# Benchmark #03 — AWS Lambda / Cloud AI Guardrail Sidecar (100,000 Prompts)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Simulate a real-world **AI Prompt-Injection & Secret-Leak Guardrail Sidecar** processing **100,000 prompts** (`prompts_100k.txt`), measuring cold compile time, internal scan latency, end-to-end process wall time (including cold start), and exact allow/block parity.

## Live Verified Results (Windows 11 x64)

| Implementation | Cold Compile | Internal Scan Time | Process Wall Time (incl. Cold Start) | Total Build + Run | Requests / Allowed / Blocked | Compile-Time Sandbox |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| **ALTRON Engine v74.0** (`cap [no_net, no_exec]` + `mmap_open_huge`) | **65.18 ms** | **31.00 ms** | **123.56 ms** | **188.74 ms** | `100000 / 70000 / 30000` | **Yes (`ALCAP1` enforced)** |
| **Rust** (`--release`, LTO) | 6,737.63 ms | **24.82 ms** | **60.62 ms** | 6,798.25 ms | `100000 / 70000 / 30000` | None built-in |
| **Python 3** (`sidecar.py`) | N/A (interpreted) | 157.40 ms | 1,244.65 ms | 1,244.65 ms | `100000 / 70000 / 30000` | None built-in |

## Key Findings (Honest Comparison)
- **vs. Python 3 (standard AI/LLM sidecar stack):** ALTRON v74.0 is **5.08x faster** on internal prompt scanning (`31 ms` vs `157.40 ms`) and **10.07x faster** on full process wall time including cold start (`123.56 ms` vs `1,244.65 ms`) — directly slashing serverless cold-start overhead.
- **vs. Rust (`--release`, LTO):**
  - ALTRON compiles **103.4x faster** (`65.18 ms` vs `6,737.63 ms`) and finishes full build + run **36.0x faster** (`188.74 ms` vs `6,798.25 ms`).
  - Rust wins raw steady-state execution (`24.82 ms` vs `31 ms`, ~1.25x faster) and binary size (`390.7 KB` vs `1.26 MiB`).
  - ALTRON adds **compile-time capability isolation** (`cap [no_net, no_exec]`) so the guardrail binary cannot open network sockets or spawn shells — a guarantee neither Python nor Rust enforces at the language level.

## Files
- `gen_prompts.py` — Deterministic generator for 100,000 test prompts (`70,000` benign, `30,000` injection/secret payloads)
- `sidecar.py` — Python 3 reference guardrail
- `sidecar_rust/` — Rust `--release` reference guardrail
- `sidecar_altron.altr` — Pure ALTRON v74.0 zero-copy `mmap` guardrail with `cap [no_net, no_exec]`

## Reproducing Locally (PowerShell)
```powershell
python gen_prompts.py

# Python 3
Measure-Command { python sidecar.py | Out-Host }

# Rust
Push-Location sidecar_rust
cargo clean
Measure-Command { cargo build --release }
Pop-Location
Measure-Command { .\sidecar_rust\target\release\sidecar_rust.exe | Out-Host }

# ALTRON v74.0
Measure-Command { altrc_v74_0.exe sidecar_altron.altr -o sidecar_altr.bin }
Move-Item -Force sidecar_altr.bin sidecar_altr.exe
Measure-Command { .\sidecar_altr.exe | Out-Host }
```
