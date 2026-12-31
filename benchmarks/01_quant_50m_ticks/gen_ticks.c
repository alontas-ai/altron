/* Deterministic 64-byte Little-Endian L2 Market Tick Generator (Amarjeet Spec)
 * Compile: gcc -std=c99 -O3 -Wall -Wextra -Werror gen_ticks.c -o gen_ticks.exe
 * Usage:   ./gen_ticks.exe 10000000 ticks_10m.bin
 *          ./gen_ticks.exe 50000000 ticks_50m.bin
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    uint64_t ts_ms;
    uint32_t token_id;
    uint32_t flags;
    double   ltp;
    double   bid1;
    double   ask1;
    uint32_t bid_qty1;
    uint32_t ask_qty1;
    uint64_t volume;
    uint64_t oi;
} Tick64;

static uint64_t xorshift64(uint64_t *s) {
    uint64_t x = *s;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    *s = x;
    return x;
}

int main(int argc, char **argv) {
    if (sizeof(Tick64) != 64) {
        fprintf(stderr, "Tick64 size mismatch: %zu\n", sizeof(Tick64));
        return 1;
    }
    uint64_t n = (argc > 1) ? strtoull(argv[1], NULL, 10) : 10000000ULL;
    const char *out = (argc > 2) ? argv[2] : "ticks_10m.bin";
    FILE *fp = fopen(out, "wb");
    if (!fp) {
        perror("fopen");
        return 1;
    }
    const size_t CHUNK = 65536;
    Tick64 *buf = (Tick64 *)malloc(CHUNK * sizeof(Tick64));
    if (!buf) {
        fclose(fp);
        return 1;
    }

    uint64_t rng = 0x9E3779B97F4A7C15ULL;
    double price = 25000.0;
    uint64_t vol = 100000;
    uint64_t written = 0;

    while (written < n) {
        size_t batch = (n - written < CHUNK) ? (size_t)(n - written) : CHUNK;
        for (size_t i = 0; i < batch; i++) {
            uint64_t r = xorshift64(&rng);
            double delta = ((int64_t)(r % 21) - 10) * 0.05;
            price += delta;
            if (price < 100.0) price = 100.0;
            double spread = 0.05 * (double)(1 + ((r >> 8) % 10));
            uint32_t bq = (uint32_t)(10 + ((r >> 16) % 500));
            uint32_t aq = (uint32_t)(10 + ((r >> 26) % 500));
            vol += (uint64_t)(1 + ((r >> 36) % 50));

            buf[i].ts_ms    = 1700000000000ULL + (written + i);
            buf[i].token_id = (uint32_t)(1000 + ((written + i) % 50));
            buf[i].flags    = 1;
            buf[i].ltp      = price;
            buf[i].bid1     = price - spread * 0.5;
            buf[i].ask1     = price + spread * 0.5;
            buf[i].bid_qty1 = bq;
            buf[i].ask_qty1 = aq;
            buf[i].volume   = vol;
            buf[i].oi       = 500000 + ((r >> 44) % 10000);
        }
        if (fwrite(buf, sizeof(Tick64), batch, fp) != batch) {
            perror("fwrite");
            free(buf);
            fclose(fp);
            return 1;
        }
        written += batch;
    }

    free(buf);
    fclose(fp);
    printf("Generated %llu ticks (%llu bytes) -> %s\n",
           (unsigned long long)n, (unsigned long long)(n * 64ULL), out);
    return 0;
}
