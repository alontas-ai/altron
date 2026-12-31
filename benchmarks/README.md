# ALTRON Public Benchmark Suite (20 Real-World Workloads)

Transparent, reproducible, same-machine benchmarks comparing **ALTRON Engine v74.0** (`0% LLVM`, `0% libc`, native Win64 PE64 & static Linux ELF64) against **C99 (`gcc -O3`)**, **Rust (`--release`)**, **Go**, **Python**, and **Node.js**.

Every benchmark folder includes complete source code, checksum verification, and honest results—showing both where ALTRON wins decisively and where mature toolchains still lead.

## Master Progress Tracker

| # | Benchmark | Category | Status | Headline Result |
|---|---|---|---|---|
| **01** | [`01_quant_50m_ticks`](./01_quant_50m_ticks/) | Quant / HFT L2 Tick Stream (610 MB) | **LIVE VERIFIED** | **40.38 ms** cold compile (150x faster than Rust); **290 ms** Build+Run vs Rust **6,213 ms**; Runtime 250 ms vs Rust 133 ms / C99 138 ms |
| **02** | [`02_cold_compile_speed`](./02_cold_compile_speed/) | CI/CD Cold Compile Race (50 Functions) | **LIVE VERIFIED** | **88.13 ms** cold compile (**13.3x faster than GCC `-O3`**, **70.6x faster than Rust `--release`**); exact checksum `938640268` |
| **03** | [`03_aws_lambda_sidecar`](./03_aws_lambda_sidecar/) | AWS Lambda AI-Agent Guardrail Sidecar (100K Prompts) | **LIVE VERIFIED** | **31 ms** scan (**5.1x faster than Python**), **123.6 ms** wall (**10.1x faster than Python**), **65.2 ms** compile (**103.4x faster than Rust**), `cap [no_net, no_exec]` enforced |
| **04** | `04_docker_scratch_size` | `0% libc` Deploy Footprint & Cold Startup | Ready | Next live run |
| **05** | `05_ai_security_10_attacks` | Compile-Time `SECRET_LEAK` / `TAINT` / `CAP` | Ready | Next live run |
| **06–20** | Order-Book, Replay, Edge AI 1.58-bit, MCP, 1BRC, Ring I/O, Log Filter, UPI Risk, Sandbox, Crypto CT, Desktop IDE, Mobile XUI, 50 MB JSON, Static Linux ELF, CLBG | Full 20-Suite Roadmap | Queued | Added sequentially with live verification |
