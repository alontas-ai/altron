import time

def main():
    dim = 512
    total_w = dim * dim
    weights = bytearray(total_w)
    st = 424242
    for i in range(total_w):
        st = (st * 1103515245 + 12345) & 2147483647
        weights[i] = (st >> 16) % 3
    acts = [((j * 17) % 127) - 63 for j in range(dim)]

    t0 = time.perf_counter()
    # Run 10 reps in Python and extrapolate x10 to keep runtime under ~2s, or run 10 reps directly
    checksum = 0
    for _ in range(10):
        for r in range(dim):
            acc = 0
            base = r * dim
            for c in range(dim):
                w = weights[base + c]
                if w == 2:
                    acc += acts[c]
                elif w == 0:
                    acc -= acts[c]
            checksum = (checksum + acc) & 2147483647
    dt_ms = (time.perf_counter() - t0) * 1000.0
    print("Python 3 1.58-bit Edge AI (10 reps = 2.62M MACs; 100-rep est = 10x)")
    print(f"  10-Rep Checksum : {checksum}")
    print(f"  10-Rep Time ms  : {dt_ms:.2f} (100-rep est: {dt_ms * 10.0:.2f} ms)")

if __name__ == "__main__":
    main()
