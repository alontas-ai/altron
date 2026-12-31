import json
import time

def generate(path="mcp_100k.ndjson", n=100000):
    methods = ["tools/call", "tools/list", "ping"]
    with open(path, "w", encoding="utf-8") as f:
        for i in range(n):
            m = methods[i % 3]
            f.write(f'{{"jsonrpc":"2.0","id":{i+1},"method":"{m}","params":{{"tool":"check","v":{i%97}}}}}\n')

def bench_py(path="mcp_100k.ndjson"):
    t0 = time.perf_counter()
    c_call = c_list = c_ping = 0
    id_sum = 0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            m = obj["method"]
            if m == "tools/call":
                c_call += 1
            elif m == "tools/list":
                c_list += 1
            elif m == "ping":
                c_ping += 1
            id_sum = (id_sum + obj["id"]) & 2147483647
    dt_ms = (time.perf_counter() - t0) * 1000.0
    print("Python 3 MCP JSON-RPC 2.0 Router (json.loads, 100K frames)")
    print(f"  call={c_call} list={c_list} ping={c_ping} | id_sum={id_sum} | Time={dt_ms:.2f} ms")

if __name__ == "__main__":
    generate()
    bench_py()
