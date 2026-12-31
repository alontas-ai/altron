# ALTRON Public Benchmark Suite (20 Real-World Workloads)

Transparent, reproducible, same-machine benchmarks comparing **ALTRON Engine v74.0** (`0% LLVM`, `0% libc`, native Win64 PE64 & static Linux ELF64) against **C99 (`gcc -O3`)**, **Rust (`--release`)**, **Go**, **Python**, and **Node.js**.

Every benchmark folder includes complete source code, checksum verification, and honest results—showing both where ALTRON wins decisively and where mature toolchains still lead.

## Master Progress Tracker

| # | Benchmark | Category | Status | Headline Result |
|---|---|---|---|---|
| **01** | [`01_quant_50m_ticks`](./01_quant_50m_ticks/) | Quant / HFT L2 Tick Stream (610 MB) | **LIVE VERIFIED** | **40.38 ms** cold compile (150x faster than Rust); **290 ms** Build+Run vs Rust **6,213 ms**; Runtime 250 ms vs Rust 133 ms / C99 138 ms |
| **02** | [`02_cold_compile_speed`](./02_cold_compile_speed/) | CI/CD Cold Compile Race (50 Functions) | **LIVE VERIFIED** | **88.13 ms** cold compile (**13.3x faster than GCC `-O3`**, **70.6x faster than Rust `--release`**); exact checksum `938640268` |
| **03** | [`03_aws_lambda_sidecar`](./03_aws_lambda_sidecar/) | AWS Lambda AI-Agent Guardrail Sidecar (100K Prompts) | **LIVE VERIFIED** | **31 ms** scan (**5.1x faster than Python**), **123.6 ms** wall (**10.1x faster than Python**), **65.2 ms** compile (**103.4x faster than Rust**), `cap [no_net, no_exec]` enforced |
| **04** | [`04_docker_scratch_size`](./04_docker_scratch_size/) | `0% libc` Deploy Footprint & Cold Startup | **LIVE VERIFIED** | **1.26 MiB** binary + **0 MB** runtime, **27.02 ms** avg start (**23.9x faster than Python** `645.21 ms` / `402.4 MB` runtime); C99 `21.69 ms` / Rust `22.84 ms` |
| **05** | [`05_ai_security_10_attacks`](./05_ai_security_10_attacks/) | 10 Real-World AI & Memory Security Attacks | **LIVE VERIFIED** | **9/10 BLOCKED / CONTAINED** at compile/audit/fault-trap layer (`cap`, `ct fn`, `ALCAP1` Exit 79, `resilient fn`, `transact`); 1 open check on `budget(50)` |
| **06** | `06_orderbook_tail_latency` | Zero-GC Tail Latency (p50 / p99 / Max) | In Progress | C99 & Python captured; ALTRON capture next |
| **07** | [`07_deterministic_replay`](./07_deterministic_replay/) | Deterministic Simulation Replay (`--sim-seed`, 100K steps) | **LIVE VERIFIED** | **557–679 µs** (**71x–87x faster than Python** `48.3 ms`); **100% bit-identical** replay (`HASH=1648125715`) |
| **08** | `08_edge_ai_158bit` | 1.58-Bit Ternary Edge AI MatVec (26.2M ops) | Ready | Next live run |
| **09** | `09_mcp_jsonrpc_server` | MCP JSON-RPC 2.0 Router (100K frames) | Ready | Next live run |
| **10** | `10_1brc_columnar_scan` | 10M-Row Columnar Telemetry Scan (160 MB) | Ready | Next live run |
| **11–20** | Ring I/O Proxy, Log Filter, UPI Fixed-Point Risk, Plugin Sandbox, Crypto CT, Desktop IDE, Mobile XUI, 50 MB JSON, Static Linux ELF, CLBG | Full 20-Suite Roadmap | Queued | Added sequentially with live verification |
