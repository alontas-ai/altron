# ALTRON Public Benchmark Suite (20 Real-World Workloads)

Transparent, reproducible, same-machine benchmarks comparing **ALTRON Engine v75.0 ("Zero-Gap Native Optimizer")** (`0% LLVM`, `0% libc`, native Win64 PE64 & static Linux ELF64) against **C99 (`gcc -O3 -march=native`)**, **Rust (`--release`, LTO)**, and **Python 3**.

Every benchmark folder includes complete source code, bit-exact checksum verification, and honest results—showing both where ALTRON dominates and where mature toolchains still lead.

## Master Progress Tracker (`20 / 20 LIVE VERIFIED` — Windows 11 x64)

| # | Benchmark | Category | Status | Headline Result (Engine v75.0 Live) |
|---|---|---|---|---|
| **01** | [`01_quant_50m_ticks`](./01_quant_50m_ticks/) | Quant / HFT L2 Tick Stream (610 MB) | **LIVE VERIFIED** | **40.38–45.53 ms** cold compile (**133x–150x faster than Rust**); **290 ms** Build+Run vs Rust **6,213 ms**; Runtime 250 ms vs Rust 133 ms / C99 138 ms |
| **02** | [`02_cold_compile_speed`](./02_cold_compile_speed/) | CI/CD Cold Compile Race (50 Functions) | **LIVE VERIFIED** | **88.13 ms** cold compile (**13.3x faster than GCC `-O3`**, **70.6x faster than Rust `--release`**); exact checksum `938640268` |
| **03** | [`03_aws_lambda_sidecar`](./03_aws_lambda_sidecar/) | AWS Lambda AI-Agent Guardrail Sidecar (100K Prompts) | **LIVE VERIFIED** | **31 ms** scan (**5.1x faster than Python**), **123.6 ms** wall (**10.1x faster than Python**), **65.2 ms** compile (**103.4x faster than Rust**), `cap [no_net, no_exec]` enforced |
| **04** | [`04_docker_scratch_size`](./04_docker_scratch_size/) | `0% libc` Deploy Footprint & Cold Startup | **LIVE VERIFIED** | **17.36 ms** avg startup (**beats C99 `21.69 ms`, Rust `22.84 ms`, & Python `645.21 ms` by 37.2x!**); `--pe64-zero` emits **4,096 B (4.00 KiB)** PE64 (stdout/AV polish tracked) |
| **05** | [`05_ai_security_10_attacks`](./05_ai_security_10_attacks/) | 10 Real-World AI & Memory Security Attacks | **LIVE VERIFIED** | **10 / 10 BLOCKED / CONTAINED** natively (`cap`, `ct fn`, `budget(50)` Exit 80, `ALCAP1` Exit 79, `resilient fn`, `transact`) |
| **06** | [`06_orderbook_tail_latency`](./06_orderbook_tail_latency/) | Zero-GC Tail Latency (500K alloc/reset) | **LIVE VERIFIED** | **12.91 ms** total, **p50 23 µs / p99 64 µs / Max 172 µs** (**3.1x–4.0x faster than C99 `malloc`**, **29.4x–37.9x faster than Python GC**) |
| **07** | [`07_deterministic_replay`](./07_deterministic_replay/) | Deterministic Simulation Replay (`--sim-seed`, 100K steps) | **LIVE VERIFIED** | **557–679 µs** (**71x–87x faster than Python** `48.3 ms`); **100% bit-identical** replay (`HASH=1648125715`) |
| **08** | [`08_edge_ai_158bit`](./08_edge_ai_158bit/) | 1.58-Bit Ternary Edge AI MatVec (26.2M ops) | **LIVE VERIFIED** | **34.00 ms** (**10.4x faster than v74**, **5.67x faster than `gcc -O3 -march=native` `192.9 ms`**, **118.9x faster than Python!**), `cap` sealed, exact `2145208148` |
| **09** | [`09_mcp_jsonrpc_server`](./09_mcp_jsonrpc_server/) | MCP JSON-RPC 2.0 Router (100K frames) | **LIVE VERIFIED** | **64.37 ms** (**1.55M msg/s**, **6.50x faster than Python** `418.6 ms`), `cap [no_net, no_exec]`, exact parity |
| **10** | [`10_1brc_columnar_scan`](./10_1brc_columnar_scan/) | 10M-Row Columnar Telemetry Scan (160 MB) | **LIVE VERIFIED** | **53.92 ms** (**2.97 GB/s**, **1.68x faster than `gcc -O3 -march=native` `90.36 ms`!**), `0% LLVM`, exact `Mean=20.953775` |
| **11** | [`11_api_ring_io_proxy`](./11_api_ring_io_proxy/) | Batched Ring I/O Read (`ring_prep_read_fd`, 4 MB) | **LIVE VERIFIED** | **42.72 ms** (**4.05x faster than v74** `172.93 ms`), exact parity (`4,096,000 B`, `Checksum=246000`); Python single-handle `11.58 ms` |
| **12** | [`12_cloud_log_filter`](./12_cloud_log_filter/) | Cloud Log Anomaly Filter (500K lines, 35 MB) | **LIVE VERIFIED** | **113.37 ms** (**1.67x faster than Python** `188.83 ms`), `cap [no_net, no_exec]`, exact `100,000` errors |
| **13** | [`13_upi_fixedpoint_risk`](./13_upi_fixedpoint_risk/) | Real-Time UPI Fixed-Point Risk Engine (1M txns) | **LIVE VERIFIED** | **2.97 ms** (**336.4M txns/s**, **3.85x faster than `gcc -O3` `11.46 ms`**, **223.3x faster than Python!**), `cap [no_net, no_fs, no_exec]` |
| **14** | [`14_plugin_sandbox_overhead`](./14_plugin_sandbox_overhead/) | Koka Evidence Effects (`eff_call2`, 10M calls) | **LIVE VERIFIED** | **72.50 ms** (**7.25 ns/call**, **137.9M calls/s**, **42.1x faster than Python** `3,049 ms` est.) |
| **15** | [`15_crypto_constant_time`](./15_crypto_constant_time/) | Constant-Time Crypto (`ct fn`, 1M checks) | **LIVE VERIFIED** | **98.96 ms** total (**1.10x** flat match/mismatch ratio vs Python `113.59 ms` / `1.93x`), compiler-verified `CT-VIOLATION` |
| **16** | [`16_desktop_ide_footprint`](./16_desktop_ide_footprint/) | Native Desktop IDE & Suite Footprint | **LIVE VERIFIED** | **7.55 MiB total** for 6 full native apps (`AlontasStudio`, `PULSE`, `ONE`, `altrc_v74_0`, `MCP`, `LSP`; `1.26 MiB` each, `0% Electron`) |
| **17** | [`17_mobile_xui_bandwidth`](./17_mobile_xui_bandwidth/) | Mobile XUI Binary Frames (100K frames) | **LIVE VERIFIED** | **1.90 ms** (**232.0x faster than Python** `440.4 ms`) & **2.75x smaller wire payload** (`3.05 MiB` vs `8.38 MiB` JSON), exact checksum |
| **18** | [`18_cli_json_50mb_parse`](./18_cli_json_50mb_parse/) | 55 MiB JSON Telemetry Scan (750K rows) | **LIVE VERIFIED** | **282.98 ms** (**199.1 MB/s**, **9.35x faster than Python** `2,644.8 ms`), `cap [no_net, no_exec]`, exact `Sum=376496745` |
| **19** | [`19_linux_edge_static_elf`](./19_linux_edge_static_elf/) | Cross-Compiled Static Linux ELF64 (from Win11) | **LIVE VERIFIED** | **8,222 B (8.03 KiB)** static ELF64 x86-64 (`0% libc`, `FROM scratch` ready) compiled in **77.22 ms** (`0% WSL/Docker/GCC`) |
| **20** | [`20_clbg_algorithms`](./20_clbg_algorithms/) | CLBG 10M Prime Sieve (`664,579` primes) | **LIVE VERIFIED** | **38.18 ms** (**2.89x faster than v74**, **virtual tie 1.02x with `gcc -O3 -march=native` `37.35 ms`**, **3.33x faster than Python**), exact `664,579` |

**Suite Progress: `20 / 20 LIVE VERIFIED` on Windows 11 x64 (`altrc_v75_0.exe`, `0% LLVM`, `0% libc`, `0%` compiler source leaks).**
