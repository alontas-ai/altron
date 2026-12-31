import time

def main():
    path = "cloud_logs_500k.txt"
    templates = [
        "2026-12-31T10:00:00Z INFO  svc=gateway status=200 latency=12ms req=ok\n",
        "2026-12-31T10:00:01Z INFO  svc=auth    status=200 latency=8ms  req=ok\n",
        "2026-12-31T10:00:02Z WARN  svc=cache   status=429 latency=45ms req=retry\n",
        "2026-12-31T10:00:03Z ERROR svc=payment status=500 latency=99ms req=fail\n",
        "2026-12-31T10:00:04Z INFO  svc=search  status=200 latency=14ms req=ok\n",
    ]
    with open(path, "w", encoding="utf-8") as f:
        for i in range(500000):
            f.write(templates[i % 5])

    t0 = time.perf_counter()
    errors = 0
    total = 0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            total += 1
            if "ERROR" in line:
                errors += 1
    dt_ms = (time.perf_counter() - t0) * 1000.0
    print(f"Python 3 Cloud Log Filter (500K lines) | Total={total} | Errors={errors} | Time={dt_ms:.2f} ms")

if __name__ == "__main__":
    main()
