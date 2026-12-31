# Benchmark #11 — Batched Ring I/O Read (`std_ring_io.altr`, 1,000 × 4 KB)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Benchmark ALTRON v74.0's batched `std_ring_io` API (`ring_create`, `ring_prep_read`, `ring_submit_wait`, `ring_cqe_bytes`) reading 1,000 × 4 KB chunks (`4,096,000` bytes) at deterministic offsets vs Python 3 single-handle `seek + read`, verifying exact byte count and checksum parity.

## Live Verified Results (Windows 11 x64)

| Implementation | Total Bytes | Checksum | Time | Notes |
| --- | ---: | ---: | ---: | --- |
| **Python 3** (single open handle `seek + read`) | `4,096,000` | `246000` | **11.58 ms** (`11,582 µs`) | Keeps 1 OS file handle open across all 1,000 reads |
| **ALTRON Engine v74.0** (`ring_prep_read` by path, batch=8) | `4,096,000` | `246000` | 172.93 ms (`172,926 µs`) | Re-opens path per SQE on Win32; exact parity |

## Honest Engineering Takeaway
- **Exact Parity Confirmed:** Both read `4,096,000` bytes and match checksum `246000`.
- **Honest Bottleneck Identified:** `ring_prep_read(ring, path, ...)` takes a file path string and re-opens the Win32 handle on each submission, making it slower than a single pre-opened handle (`172.93 ms` vs `11.58 ms`). For maximum file scan throughput on Win64 today, use `mmap_open_huge` (verified at **1.52–2.44 GB/s** in Benchmarks #01 and #10); adding a handle-based `ring_prep_read_fd` is a clear next optimization for `std_ring_io`.
