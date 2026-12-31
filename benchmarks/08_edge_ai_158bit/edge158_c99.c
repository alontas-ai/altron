#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <windows.h>

int main(void) {
    LARGE_INTEGER freq, t0, t1;
    QueryPerformanceFrequency(&freq);

    const int dim = 512;
    const int total_w = dim * dim;
    uint8_t *weights = (uint8_t *)malloc(total_w);
    int64_t *acts = (int64_t *)malloc(dim * sizeof(int64_t));

    int64_t st = 424242;
    for (int i = 0; i < total_w; i++) {
        st = (st * 1103515245LL + 12345LL) & 2147483647LL;
        weights[i] = (uint8_t)((st >> 16) % 3);
    }
    for (int j = 0; j < dim; j++) {
        acts[j] = ((j * 17) % 127) - 63;
    }

    QueryPerformanceCounter(&t0);
    int64_t checksum = 0;
    for (int rep = 0; rep < 100; rep++) {
        for (int r = 0; r < dim; r++) {
            int64_t acc = 0;
            const uint8_t *row = weights + (r * dim);
            for (int c = 0; c < dim; c++) {
                uint8_t w = row[c];
                if (w == 2) acc += acts[c];
                else if (w == 0) acc -= acts[c];
            }
            checksum = (checksum + acc) & 2147483647LL;
        }
    }
    QueryPerformanceCounter(&t1);
    double ms = ((double)(t1.QuadPart - t0.QuadPart) * 1000.0) / (double)freq.QuadPart;

    printf("C99 1.58-bit Edge AI (gcc -O3 -march=native, 26.2M ternary MACs)\n");
    printf("  Checksum : %lld\n", (long long)checksum);
    printf("  Time ms  : %.2f\n", ms);
    free(weights);
    free(acts);
    return 0;
}
