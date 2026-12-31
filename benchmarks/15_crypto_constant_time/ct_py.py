import hmac
import time

def main():
    key = b"9876543210abcdef"
    bad = b"9876543210abcde0"

    t0 = time.perf_counter()
    ok_hits = 0
    for _ in range(500000):
        if hmac.compare_digest(key, key):
            ok_hits += 1
    t1 = time.perf_counter()

    bad_hits = 0
    for _ in range(500000):
        if hmac.compare_digest(key, bad):
            bad_hits += 1
    t2 = time.perf_counter()

    print("Python 3 Constant-Time Crypto (hmac.compare_digest, 1M checks)")
    print(f"  Match(500K): hits={ok_hits} time_us={int((t1 - t0)*1_000_000)}")
    print(f"  Mismatch(500K): hits={bad_hits} time_us={int((t2 - t1)*1_000_000)}")

if __name__ == "__main__":
    main()
