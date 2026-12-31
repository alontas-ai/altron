# Benchmark #11 — Batched Ring I/O Read (`std_ring_io.altr`, 1,000 × 4 KB)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0 -> **v75.0**)

## Live Verified Results (Windows 11 x64, Exact `Bytes=4096000 | Checksum=246000`)

| Implementation | Total Bytes | Checksum | Time | Improvement vs. v74.0 |
| --- | ---: | ---: | ---: | ---: |
| **Python 3** (single open handle `seek + read`) | `4,096,000` | `246000` | **11.58 ms** (`11,582 µs`) | — |
| **ALTRON Engine v75.0** (`ring_open` + `ring_prep_read_fd`, batch=8) | `4,096,000` | `246000` | **42.72 ms** (`42,720 µs`) | **4.05x faster than v74.0** |
| **ALTRON Engine v74.0** (`ring_prep_read` path-reopen baseline) | `4,096,000` | `246000` | 172.93 ms (`172,926 µs`) | 1.0x |

## Honest Analysis
- Persistent-handle `ring_prep_read_fd` cut Win32 Ring I/O latency by **4.05x** (`172.93 ms` -> **`42.72 ms`**) with bit-exact parity (`4,096,000 B`, `Checksum=246000`).
- On Windows 11, Python's buffered C `stdio` (`11.58 ms`) still leads on small 4 KB random reads; for multi-GB file scans on Win64, ALTRON's `mmap_open_huge` (`2.44–2.97 GB/s`) remains the fastest path.
