# Benchmark #09 — Zero-Dependency MCP JSON-RPC 2.0 Router (100,000 Frames)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Measure high-throughput **Model Context Protocol (MCP) JSON-RPC 2.0** request parsing and method dispatching (`tools/call`, `tools/list`, `ping` + `id` extraction) across **100,000 NDJSON frames** inside a `cap [no_net, no_exec]` zero-copy `mmap` ALTRON binary vs Python 3 `json.loads`.

## Live Verified Results (Windows 11 x64)

| Implementation | Total Time (100K frames) | Throughput | Routed Counts (`call / list / ping`) | `id_sum` Parity |
| --- | ---: | ---: | --- | ---: |
| **ALTRON Engine v74.0** (`cap [no_net, no_exec]` + `mmap`) | **64.37 ms** (`64,366 µs`) | **1,553,615 msg/sec** | `33334 / 33333 / 33333` | `705082704` |
| **Python 3** (`json.loads`) | 418.57 ms | 238,909 msg/sec | `33334 / 33333 / 33333` | `705082704` |

## Key Findings
- **6.50x Faster MCP Frame Routing:** ALTRON v74.0 parses and dispatches **1.55 million JSON-RPC 2.0 frames/sec** in a single zero-copy `mmap` pass (`64.37 ms` vs Python's `418.57 ms`) with **100% exact routing and ID checksum parity** (`705082704`).
- **Built-In Agent Isolation:** Enforces `cap [no_net, no_exec]` at compile time so a compromised MCP parser cannot spawn shells or exfiltrate payloads over the network.
