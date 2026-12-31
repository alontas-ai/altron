#include <stdio.h>
#include <stdint.h>
#include <windows.h>

int main(void) {
    LARGE_INTEGER freq, t0, t1;
    QueryPerformanceFrequency(&freq);
    QueryPerformanceCounter(&t0);

    int64_t st = 777123;
    int64_t flagged = 0;
    int64_t paise_sum = 0;
    for (int i = 0; i < 1000000; i++) {
        st = (st * 1103515245LL + 12345LL) & 2147483647LL;
        int64_t amt_paise = 100 + (st % 5000000LL);
        int64_t velocity = (st >> 8) & 31;
        int64_t merchant_risk = (st >> 13) & 15;
        int score = 0;
        if (amt_paise > 2500000) score += 40;
        if (velocity > 20) score += 35;
        if (merchant_risk >= 12) score += 30;
        if (score >= 70) flagged++;
        paise_sum = (paise_sum + amt_paise) & 2147483647LL;
    }

    QueryPerformanceCounter(&t1);
    int64_t us = ((t1.QuadPart - t0.QuadPart) * 1000000LL) / freq.QuadPart;
    printf("C99 UPI Risk Engine (1M txns, gcc -O3) | Flagged=%lld | PaiseHash=%lld | Time_us=%lld\n",
           (long long)flagged, (long long)paise_sum, (long long)us);
    return 0;
}
