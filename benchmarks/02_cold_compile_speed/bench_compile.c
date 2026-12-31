/* Benchmark #02: CI/CD Cold Compile Speed (50 Functions, C99) */
#include <stdint.h>
#include <stdio.h>

static int64_t f01(int64_t x) { return (x * 3 + 7) ^ (x >> 1); }
static int64_t f02(int64_t x) { return (x * 5 + 11) ^ (x >> 2); }
static int64_t f03(int64_t x) { return (x * 7 + 13) ^ (x >> 1); }
static int64_t f04(int64_t x) { return (x * 11 + 17) ^ (x >> 3); }
static int64_t f05(int64_t x) { return (x * 13 + 19) ^ (x >> 1); }
static int64_t f06(int64_t x) { return (x * 17 + 23) ^ (x >> 2); }
static int64_t f07(int64_t x) { return (x * 19 + 29) ^ (x >> 1); }
static int64_t f08(int64_t x) { return (x * 23 + 31) ^ (x >> 3); }
static int64_t f09(int64_t x) { return (x * 29 + 37) ^ (x >> 1); }
static int64_t f10(int64_t x) { return (x * 31 + 41) ^ (x >> 2); }

static int64_t f11(int64_t x) { return f01(x) + f02(x + 1); }
static int64_t f12(int64_t x) { return f03(x) + f04(x + 2); }
static int64_t f13(int64_t x) { return f05(x) + f06(x + 3); }
static int64_t f14(int64_t x) { return f07(x) + f08(x + 4); }
static int64_t f15(int64_t x) { return f09(x) + f10(x + 5); }
static int64_t f16(int64_t x) { return f11(x) ^ f12(x + 1); }
static int64_t f17(int64_t x) { return f13(x) ^ f14(x + 2); }
static int64_t f18(int64_t x) { return f15(x) ^ f11(x + 3); }
static int64_t f19(int64_t x) { return f16(x) + f17(x + 4); }
static int64_t f20(int64_t x) { return f18(x) + f19(x + 5); }

static int64_t f21(int64_t x) { int64_t s = 0; for (int64_t i = 0; i < 8; i++) s += f01(x + i); return s; }
static int64_t f22(int64_t x) { int64_t s = 0; for (int64_t i = 0; i < 8; i++) s += f02(x + i); return s; }
static int64_t f23(int64_t x) { int64_t s = 0; for (int64_t i = 0; i < 8; i++) s += f03(x + i); return s; }
static int64_t f24(int64_t x) { int64_t s = 0; for (int64_t i = 0; i < 8; i++) s += f04(x + i); return s; }
static int64_t f25(int64_t x) { int64_t s = 0; for (int64_t i = 0; i < 8; i++) s += f05(x + i); return s; }
static int64_t f26(int64_t x) { int64_t s = 0; for (int64_t i = 0; i < 8; i++) s += f06(x + i); return s; }
static int64_t f27(int64_t x) { int64_t s = 0; for (int64_t i = 0; i < 8; i++) s += f07(x + i); return s; }
static int64_t f28(int64_t x) { int64_t s = 0; for (int64_t i = 0; i < 8; i++) s += f08(x + i); return s; }
static int64_t f29(int64_t x) { int64_t s = 0; for (int64_t i = 0; i < 8; i++) s += f09(x + i); return s; }
static int64_t f30(int64_t x) { int64_t s = 0; for (int64_t i = 0; i < 8; i++) s += f10(x + i); return s; }

static int64_t f31(int64_t x) { if ((x & 1) == 0) return f21(x) + f22(x); return f23(x) + f24(x); }
static int64_t f32(int64_t x) { if ((x & 2) == 0) return f25(x) + f26(x); return f27(x) + f28(x); }
static int64_t f33(int64_t x) { if ((x & 4) == 0) return f29(x) + f30(x); return f21(x) ^ f30(x); }
static int64_t f34(int64_t x) { return f31(x) + f32(x + 1); }
static int64_t f35(int64_t x) { return f32(x) + f33(x + 2); }
static int64_t f36(int64_t x) { return f33(x) + f31(x + 3); }
static int64_t f37(int64_t x) { return f34(x) ^ f35(x + 1); }
static int64_t f38(int64_t x) { return f35(x) ^ f36(x + 2); }
static int64_t f39(int64_t x) { return f36(x) ^ f34(x + 3); }
static int64_t f40(int64_t x) { return f37(x) + f38(x) + f39(x); }

static int64_t f41(int64_t x) { return f40(x) + f20(x + 1); }
static int64_t f42(int64_t x) { return f41(x) ^ f19(x + 2); }
static int64_t f43(int64_t x) { return f42(x) + f18(x + 3); }
static int64_t f44(int64_t x) { return f43(x) ^ f17(x + 4); }
static int64_t f45(int64_t x) { return f44(x) + f16(x + 5); }
static int64_t f46(int64_t x) { return f45(x) ^ f15(x + 6); }
static int64_t f47(int64_t x) { return f46(x) + f14(x + 7); }
static int64_t f48(int64_t x) { return f47(x) ^ f13(x + 8); }
static int64_t f49(int64_t x) { return f48(x) + f12(x + 9); }
static int64_t f50(int64_t x) { return f49(x) ^ f11(x + 10); }

int main(void) {
    int64_t acc = 0;
    for (int64_t i = 0; i < 1000; i++) acc += f50(i);
    printf("C99 Checksum: %lld\n", (long long)acc);
    return 0;
}
