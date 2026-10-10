/* Reduced deterministic model of the two assignments, NOT a server exploit.
   A sentinel avoids reading indeterminate C storage in the test. */
#include <assert.h>
#include <stdio.h>
struct def { unsigned len, frac; };
static struct def assign(int fixed, int has_len, int has_dec) {
    struct def result = {0, 999};
    result.len = has_len ? 12 : 0;
    if (has_dec) result.frac = 2;
    else if (fixed) result.frac = 0;
    else result.len = 0;
    return result;
}
int main(void) {
    for (int len=0; len<2; ++len) for (int dec=0; dec<2; ++dec) {
        struct def old=assign(0,len,dec), fixed=assign(1,len,dec);
        printf("length=%d scale=%d original=(%u,%u) fixed=(%u,%u)\n",len,dec,old.len,old.frac,fixed.len,fixed.frac);
        assert(fixed.len == (len ? 12u : 0u));
        assert(fixed.frac == (dec ? 2u : 0u));
        if (!dec) assert(old.frac == 999);
    }
}
