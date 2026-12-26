/* Independent streaming reference. No input allocation. */
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
int main(void) {
    uint64_t seed = 12345, filtered = 0, totals[256] = {0};
    for (int i = 0; i < 10000000; ++i) {
        seed = seed * 48271 % 2147483647;
        uint64_t amount = seed >> 8;
        if (seed >= (UINT64_C(1) << 30)) filtered += amount;
        totals[seed & 255] += amount;
    }
    printf("%" PRIu64, filtered);
    for (int i = 0; i < 256; ++i) printf(" %" PRIu64, totals[i]);
    puts("");
    return 0;
}
