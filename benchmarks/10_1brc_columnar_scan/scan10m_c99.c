#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <windows.h>

typedef struct {
    int64_t station;
    double temp;
} Row;

int main(void) {
    const int64_t N = 10000000;
    const char *path = "telemetry_10m.bin";
    FILE *f = fopen(path, "wb");
    if (!f) return 1;

    Row *chunk = (Row *)malloc(100000 * sizeof(Row));
    int64_t st = 987654321;
    for (int64_t base = 0; base < N; base += 100000) {
        for (int i = 0; i < 100000; i++) {
            st = (st * 1103515245LL + 12345LL) & 2147483647LL;
            chunk[i].station = st & 1023;
            chunk[i].temp = -20.0 + ((double)((st >> 10) & 8191) * 0.01);
        }
        fwrite(chunk, sizeof(Row), 100000, f);
    }
    fclose(f);
    free(chunk);

    // Now benchmark C99 scan directly
    HANDLE hFile = CreateFileA(path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    HANDLE hMap = CreateFileMappingA(hFile, NULL, PAGE_READONLY, 0, 0, NULL);
    const Row *rows = (const Row *)MapViewOfFile(hMap, FILE_MAP_READ, 0, 0, 0);

    LARGE_INTEGER freq, t0, t1;
    QueryPerformanceFrequency(&freq);
    QueryPerformanceCounter(&t0);

    double mn = 1e9, mx = -1e9, sum = 0.0;
    for (int64_t i = 0; i < N; i++) {
        double t = rows[i].temp;
        if (t < mn) mn = t;
        if (t > mx) mx = t;
        sum += t;
    }

    QueryPerformanceCounter(&t1);
    double ms = ((double)(t1.QuadPart - t0.QuadPart) * 1000.0) / (double)freq.QuadPart;
    UnmapViewOfFile(rows);
    CloseHandle(hMap);
    CloseHandle(hFile);

    printf("C99 1BRC-Style 10M-Row Scan (160 MB, gcc -O3 -march=native)\n");
    printf("  Min=%.2f Max=%.2f Mean=%.6f | Time=%.2f ms\n", mn, mx, sum / (double)N, ms);
    return 0;
}
