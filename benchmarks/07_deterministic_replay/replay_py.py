import random
import sys
import time

def run_sim(seed):
    t0 = time.perf_counter_ns()
    rng = random.Random(seed)
    sim_now = 0
    balance = 1000000
    h = 0
    for _ in range(100000):
        r = rng.getrandbits(32)
        sim_now += 1 + (r & 15)
        delta = ((r >> 4) & 511) - 256
        balance += delta
        h = ((h * 31) + (balance ^ sim_now)) & 2147483647
    t1 = time.perf_counter_ns()
    print(f"SEED={seed} | SIM_NOW_MS={sim_now} | BALANCE={balance} | HASH={h} | TIME_US={(t1 - t0)//1000}")

if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 2026
    run_sim(seed)
