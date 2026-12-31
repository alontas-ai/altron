# Benchmark #18 — 55 MiB JSON Telemetry Stream Scan (750,000 Records)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Parse and aggregate **750,000 NDJSON telemetry records** (`55.00 MiB`), extracting `"latency"` across every record to compute exact `Cnt`, `Sum`, and `Max` using a `cap [no_net, no_exec]` zero-copy `mmap_open_huge` ALTRON binary vs Python 3 `json.loads`.

## Live Verified Results (Windows 11 x64)

| Implementation | Scan Time (55.00 MiB) | Throughput | Speedup | Exact Parity (`Cnt / Sum / Max`) | Compile-Time Sandbox |
| --- | ---: | ---: | ---: | --- | --- |
| **ALTRON Engine v74.0** (`cap [no_net, no_exec]` + `mmap`) | **282.98 ms (`282,979 µs`)** | **199.1 MB/s** | **9.35x faster** | `750000 / 376496745 / 999` | **Yes (`ALCAP1` sealed)** |
| **Python 3** (`json.loads`) | 2,644.75 ms | 21.3 MB/s | 1.0x | `750000 / 376496745 / 999` | None |
