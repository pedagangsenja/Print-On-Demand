/* fp8 (e4m3fn) -> bf16 dengan jadual 128 nilai (AVX512-VBMI). Dibina oleh sensenova.py */
#include <immintrin.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>
static uint8_t rendah[128], tinggi[128];
static uint16_t nilai(int x) { /* x = 0..127 */
    int e = x >> 3, m = x & 7; float f;
    if (e == 0) f = m * 0.001953125f; else { uint32_t u = ((uint32_t)(e + 120) << 23) | ((uint32_t)m << 20); memcpy(&f, &u, 4); }
    uint32_t u; memcpy(&u, &f, 4); return u >> 16;
}
void sedia(void) { for (int i = 0; i < 128; i++) { uint16_t v = nilai(i); rendah[i] = v & 255; tinggi[i] = v >> 8; } }
void buka(const uint8_t *a, uint16_t *b, ptrdiff_t n) {
    __m512i r0 = _mm512_loadu_si512(rendah), r1 = _mm512_loadu_si512(rendah + 64), t0 = _mm512_loadu_si512(tinggi), t1 = _mm512_loadu_si512(tinggi + 64);
    __m512i tanda = _mm512_set1_epi8((char)0x80), il = _mm512_set_epi64(11, 10, 3, 2, 9, 8, 1, 0), ih = _mm512_set_epi64(15, 14, 7, 6, 13, 12, 5, 4);
    ptrdiff_t k = n / 64;
#pragma omp parallel for schedule(static)
    for (ptrdiff_t i = 0; i < k; i++) {
        __m512i x = _mm512_loadu_si512(a + i * 64);
        __m512i lo = _mm512_permutex2var_epi8(r0, x, r1), hi = _mm512_or_si512(_mm512_permutex2var_epi8(t0, x, t1), _mm512_and_si512(x, tanda));
        __m512i p = _mm512_unpacklo_epi8(lo, hi), q = _mm512_unpackhi_epi8(lo, hi);
        _mm512_stream_si512((__m512i *)(b + i * 64), _mm512_permutex2var_epi64(p, il, q));
        _mm512_stream_si512((__m512i *)(b + i * 64 + 32), _mm512_permutex2var_epi64(p, ih, q));
    }
    for (ptrdiff_t i = k * 64; i < n; i++) b[i] = (uint16_t)((tinggi[a[i] & 127] << 8) | rendah[a[i] & 127] | ((a[i] & 128) << 8));
}
