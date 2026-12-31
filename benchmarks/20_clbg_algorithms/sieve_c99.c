#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <windows.h>

int main(void) {
    const int limit = 10000000;
    uint8_t *flags = (uint8_t *)calloc(limit + 1, 1);
    LARGE_INTEGER freq, t0, t1;
    QueryPerformanceFrequency(&freq);
    QueryPerformanceCounter(&t0);

    for (int i = 2; (int64_t)i * i <= limit; i++) {
        if (flags[i] == 0) {
            for (int m = i * i; m <= limit; m += i) {
                flags[m] = 1;
            }
        }
    }
    int primes = 0;
    for (int k = 2; k <= limit; k++) {
        if (flags[k] == 0) primes++;
    }

    QueryPerformanceCounter(&t1);
    int64_t us = ((t1.QuadPart - t0.QuadPart) * 1000000LL) / freq.QuadPart;
    printf("C99 CLBG Sieve (N=10M, gcc -O3) | Primes=%d | Time_us=%lld\n", primes, (long long)us);
    free(flags);
    return 0;
}
