/* C99 Reference Benchmark for 64-byte Little-Endian L2 Market Ticks
 * Compile: gcc -std=c99 -O3 -march=native -Wall -Wextra -Werror bench_c99_ref.c -o bench_c99_ref.exe
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#ifdef _WIN32
#include <windows.h>
static double now_ms(void) {
    LARGE_INTEGER f, t;
    QueryPerformanceFrequency(&f);
    QueryPerformanceCounter(&t);
    return (double)t.QuadPart * 1000.0 / (double)f.QuadPart;
}
#else
#include <time.h>
static double now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec * 1000.0 + (double)ts.tv_nsec / 1e6;
}
#endif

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

int main(int argc, char **argv) {
    const char *path = (argc > 1) ? argv[1] : "ticks_50m.bin";
    FILE *fp = fopen(path, "rb");
    if (!fp) { perror("fopen"); return 1; }

    const size_t CHUNK = 65536; /* 4 MB */
    Tick64 *buf = (Tick64 *)malloc(CHUNK * sizeof(Tick64));
    if (!buf) { fclose(fp); return 1; }

    const double alpha = 2.0 / 21.0;
    const double one_m_alpha = 1.0 - alpha;
    double ema = 0.0, spread_sum = 0.0, max_spread = 0.0, imb_sum = 0.0;
    uint64_t total = 0;

    double t0 = now_ms();
    size_t n;
    while ((n = fread(buf, sizeof(Tick64), CHUNK, fp)) > 0) {
        for (size_t i = 0; i < n; i++) {
            double ltp = buf[i].ltp;
            if (total == 0 && i == 0) ema = ltp;
            else ema = one_m_alpha * ema + alpha * ltp;
            double sp = buf[i].ask1 - buf[i].bid1;
            spread_sum += sp;
            if (sp > max_spread) max_spread = sp;
            double bq = (double)buf[i].bid_qty1;
            double aq = (double)buf[i].ask_qty1;
            imb_sum += (bq - aq) / (bq + aq);
        }
        total += n;
    }
    double dt = now_ms() - t0;
    free(buf);
    fclose(fp);

    double gb = (double)(total * 64ULL) / (1024.0 * 1024.0 * 1024.0);
    printf("C99 Reference Benchmark (gcc -O3 -march=native)\n");
    printf("  Ticks       : %llu (%.2f MB)\n", (unsigned long long)total, gb * 1024.0);
    printf("  Time        : %.2f ms (%.2f GiB/s)\n", dt, gb / (dt / 1000.0));
    printf("  Final EMA   : %.6f\n", ema);
    printf("  Mean Spread : %.6f (Max: %.6f)\n", spread_sum / (double)total, max_spread);
    printf("  Imb Sum     : %.6f\n", imb_sum);
    return 0;
}
