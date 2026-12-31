import time

def main():
    batches = 500
    per_batch = 1000
    lat_us = []
    checksum = 0
    state = 1234567

    for _ in range(batches):
        t0 = time.perf_counter_ns()
        for _ in range(per_batch):
            state = (state * 1103515245 + 12345) & 2147483647
            price = 10000 + (state & 1023)
            qty = 1 + ((state >> 10) & 255)
            order = {"price": price, "qty": qty, "pad": (0, 0, 0, 0)}
            notional = order["price"] * order["qty"]
            checksum = (checksum + notional) & 2147483647
        t1 = time.perf_counter_ns()
        lat_us.append((t1 - t0) // 1000)

    lat_us.sort()
    print("Python 3 OrderBook (GC Heap Objects, 500K alloc/collect cycles)")
    print(f"  Checksum : {checksum}")
    print(f"  Total us : {sum(lat_us)}")
    print(f"  p50  us  : {lat_us[250]}")
    print(f"  p99  us  : {lat_us[495]}")
    print(f"  Max  us  : {lat_us[499]}")

if __name__ == "__main__":
    main()
