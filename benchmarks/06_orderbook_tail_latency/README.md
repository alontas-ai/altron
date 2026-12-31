# Benchmark #06 — Zero-GC Order-Book Tail Latency (500,000 Alloc/Reset Cycles)

**Status:** LIVE VERIFIED (Windows 11 x64, Engine v74.0)

## Goal
Measure **total latency and tail latency (`p50`, `p99`, `Max`)** across 500 batches of 1,000 order-book allocation/compute/free cycles (`500,000` total frames) using ALTRON v74.0's **O(1) Linear Regions** (`std_region.altr`), compared against C99 `malloc`/`free` and Python 3 GC heap objects.

## Live Verified Results (Windows 11 x64, Exact Checksum `929566770`)

| Implementation | Total Time (500K cycles) | p50 Batch (1K orders) | p99 Batch | Max Batch | Checksum |
| --- | ---: | ---: | ---: | ---: | ---: |
| **ALTRON Engine v74.0** (`region_begin` / `region_reset`) | **12,913 µs (12.91 ms)** | **23 µs** | **64 µs** | **172 µs** | `929566770` |
| **C99** (`gcc -O3`, `malloc`/`free`) | 39,851 µs (39.85 ms) | 91 µs | 245 µs | 683 µs | `929566770` |
| **Python 3** (GC Heap Objects) | 379,577 µs (379.58 ms) | 551 µs | 2,424 µs | 2,642 µs | `929566770` |

## Key Findings
- **3.09x Faster Total & 3.97x Lower Max Tail Latency than C99 `malloc/free`:** O(1) linear region bump-allocation + pointer reset eliminates general-purpose heap allocator overhead (`p99: 64 µs` vs `245 µs`). *(Note: A custom C99 bump-arena would match ALTRON's region speed; this benchmark compares ALTRON's built-in `std_region` against standard C `malloc/free` and Python GC.)*
- **29.4x Faster Total & 37.9x Lower `p99` than Python 3 GC:** Zero stop-the-world GC spikes (`64 µs` vs `2,424 µs`).
