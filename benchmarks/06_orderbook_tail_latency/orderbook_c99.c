#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <windows.h>

static int cmp_i64(const void *a, const void *b) {
    int64_t x = *(const int64_t *)a;
    int64_t y = *(const int64_t *)b;
    return (x > y) - (x < y);
}

int main(void) {
    LARGE_INTEGER freq, t0, t1;
    QueryPerformanceFrequency(&freq);

    const int batches = 500;
    const int per_batch = 1000;
    int64_t lat_us[500];

    int64_t checksum = 0;
    int64_t state = 1234567;

    for (int b = 0; b < batches; b++) {
        QueryPerformanceCounter(&t0);
        for (int i = 0; i < per_batch; i++) {
            volatile int64_t *p = (volatile int64_t *)malloc(64);
            state = (state * 1103515245LL + 12345LL) & 2147483647LL;
            int64_t price = 10000 + (state & 1023);
            int64_t qty = 1 + ((state >> 10) & 255);
            p[0] = price;
            p[1] = qty;
            int64_t notional = p[0] * p[1];
            checksum = (checksum + notional) & 2147483647LL;
            free((void *)p);
        }
        QueryPerformanceCounter(&t1);
        lat_us[b] = ((t1.QuadPart - t0.QuadPart) * 1000000LL) / freq.QuadPart;
    }

    qsort(lat_us, batches, sizeof(int64_t), cmp_i64);
    int64_t sum_us = 0;
    for (int i = 0; i < batches; i++) sum_us += lat_us[i];

    printf("C99 OrderBook (malloc/free, 500K alloc/free cycles)\n");
    printf("  Checksum : %lld\n", (long long)checksum);
    printf("  Total us : %lld\n", (long long)sum_us);
    printf("  p50  us  : %lld\n", (long long)lat_us[250]);
    printf("  p99  us  : %lld\n", (long long)lat_us[495]);
    printf("  Max  us  : %lld\n", (long long)lat_us[499]);
    return 0;
}
