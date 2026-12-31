import time

def main():
    limit = 10000000
    t0 = time.perf_counter()
    flags = bytearray(limit + 1)
    i = 2
    while i * i <= limit:
        if flags[i] == 0:
            flags[i*i : limit+1 : i] = b"\x01" * (((limit - i*i) // i) + 1)
        i += 1
    primes = (limit - 1) - sum(flags[2:])
    us = int((time.perf_counter() - t0) * 1_000_000)
    print(f"Python 3 CLBG Sieve (N=10M, slice-optimized) | Primes={primes} | Time_us={us}")

if __name__ == "__main__":
    main()
