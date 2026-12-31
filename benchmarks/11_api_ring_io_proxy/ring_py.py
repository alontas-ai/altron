import time

def main():
    # Generate 4 MB deterministic binary blob
    size = 4 * 1024 * 1024
    data = bytes([(i * 31 + 7) & 255 for i in range(size)])
    with open("ring_data.bin", "wb") as f:
        f.write(data)

    # Benchmark 1000 x 4096-byte reads (4 MB total) at deterministic offsets
    t0 = time.perf_counter()
    checksum = 0
    total_bytes = 0
    with open("ring_data.bin", "rb") as f:
        for i in range(1000):
            off = ((i * 7919) % 1024) * 4096
            f.seek(off)
            chunk = f.read(4096)
            total_bytes += len(chunk)
            checksum = (checksum + chunk[0] + chunk[2048] + chunk[4095]) & 2147483647
    dt_us = int((time.perf_counter() - t0) * 1_000_000)
    print(f"Python 3 Seek+Read (1000 x 4KB = 4MB) | Bytes={total_bytes} | Checksum={checksum} | Time_us={dt_us}")

if __name__ == "__main__":
    main()
