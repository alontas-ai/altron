import json
import time

def main():
    n = 100000
    t0 = time.perf_counter()
    wire_bytes = 0
    checksum = 0
    for i in range(n):
        wid = i + 1
        x = (i * 13) & 1023
        y = (i * 29) & 1023
        w = 120 + (i & 255)
        h = 44 + (i & 63)
        color = 16733952 + (i & 255)
        payload = json.dumps({"id": wid, "x": x, "y": y, "w": w, "h": h, "color": color, "visible": True})
        wire_bytes += len(payload)
        checksum = (checksum + wid + x + y + w + h) & 2147483647
    us = int((time.perf_counter() - t0) * 1_000_000)
    print(f"Python 3 JSON UI Frames (100K frames) | WireBytes={wire_bytes} | Checksum={checksum} | Time_us={us}")

if __name__ == "__main__":
    main()
