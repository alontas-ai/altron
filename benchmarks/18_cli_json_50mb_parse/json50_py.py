import json
import os
import time

def main():
    path = "events_50mb.ndjson"
    n = 750000
    # Generate ~50 MB NDJSON telemetry file
    lines = []
    with open(path, "w", encoding="utf-8") as f:
        for i in range(n):
            lat = 5 + ((i * 37) % 995)
            f.write(f'{{"ts":1735650000,"svc":"api","region":"ap-south-1","latency":{lat},"ok":true}}\n')
    sz = os.path.getsize(path)

    t0 = time.perf_counter()
    cnt = 0
    lat_sum = 0
    max_lat = 0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            v = obj["latency"]
            cnt += 1
            lat_sum += v
            if v > max_lat:
                max_lat = v
    dt_ms = (time.perf_counter() - t0) * 1000.0
    print(f"Python 3 50MB JSON Scan ({sz/1048576:.2f} MiB, json.loads) | Cnt={cnt} | Sum={lat_sum} | Max={max_lat} | Time={dt_ms:.2f} ms")

if __name__ == "__main__":
    main()
