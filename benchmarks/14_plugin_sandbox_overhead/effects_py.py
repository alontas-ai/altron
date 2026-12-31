import time

def plugin_score(a, b):
    return ((a * 3) + (b ^ 17)) & 65535

def main():
    handlers = [plugin_score]
    t0 = time.perf_counter()
    acc = 0
    # 1M calls in Python (10M est = 10x)
    fn = handlers[0]
    for i in range(1000000):
        acc = (acc + fn(i, i + 7)) & 2147483647
    us = int((time.perf_counter() - t0) * 1_000_000)
    print(f"Python 3 Plugin Callback (1M calls; 10M est={us*10} us) | 1M_Acc={acc} | 1M_Time_us={us}")

if __name__ == "__main__":
    main()
