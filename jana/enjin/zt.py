# Enjin ZT "N things" (gaya SD040, Lulus Azim 16 Dis 2026), dipindah dari font-etsy/zero-talent/skrip/zt.py.
# Ukuran ikut unit W (lebar kertas) sama seperti enjin asal pada 2:3; untuk nisbah lain blok kekal di tengah.
# Tambahan untuk 5 nisbah: jika tinggi blok > HAD_BLOK x H (contoh 10 item pada 4:5), seluruh blok dikecilkan
# seragam (bentuk sama, jidar atas/bawah >= 8%). Versi b = tanpa garisan hiasan (SD040 muktamad).
from PIL import Image, ImageDraw, ImageFont

BW = 0.78            # lebar blok / W
G_T_RULE = 0.0377    # bawah caps judul -> tengah garisan
G_RULE_M = 0.032     # tengah garisan -> atas kata utama
G_T_M_NORULE = 0.045 # judul -> kata utama tanpa garisan
G_M_L = 0.050        # kata utama -> senarai
PITCH = 1.80         # jarak baris senarai / capH senarai
LISTCAP = {5: 0.075, 6: 0.070, 7: 0.064, 8: 0.059, 9: 0.054, 10: 0.050}
HAD_BLOK = 0.84      # tinggi blok maksimum / H


class Enjin:
    def __init__(self, font_path):
        self.fp = font_path
        self._c = {}

    def font(self, sz):
        sz = max(1, int(round(sz)))
        if sz not in self._c:
            self._c[sz] = ImageFont.truetype(self.fp, sz)
        return self._c[sz]

    def _ref(self, txt):
        f = self.font(1000)
        return f.getbbox(txt), f.getbbox('H')

    def fsize(self, cap_px):
        _, hb = self._ref('H')
        return cap_px * 1000 / (hb[3] - hb[1])

    def fit_width(self, txt, width):
        b, _ = self._ref(txt)
        return width * 1000 / (b[2] - b[0])

    def capof(self, sz):
        b = self.font(sz).getbbox('H')
        return b[3] - b[1]

    def draw_line(self, d, txt, x, ytop, sz, fill):
        f = self.font(sz)
        b = f.getbbox(txt)
        hb = f.getbbox('H')
        d.text((x - b[0], ytop - hb[1]), txt, font=f, fill=fill)

    def ukur(self, spec, W, k=1.0, rule=False):
        """Pulang ukuran blok (px) bagi lebar kertas W dan skala blok k."""
        bw = BW * W * k
        st = self.fit_width(spec['judul'], bw); tc = self.capof(st)
        sm = self.fit_width(spec['utama'], bw); mc = self.capof(sm)
        n = len(spec['senarai'])
        lines = ['%d. %s' % (i + 1, s) for i, s in enumerate(spec['senarai'])]
        sl = self.fsize(LISTCAP.get(n, 0.050) * W * k)
        f = self.font(sl)
        mx = max(f.getbbox(l)[2] - f.getbbox(l)[0] for l in lines)
        if mx > bw:
            sl *= bw / mx
        lc = self.capof(sl)
        pitch = PITCH * lc
        gap_tm = ((G_T_RULE + G_RULE_M) if rule else G_T_M_NORULE) * W * k
        total = tc + gap_tm + mc + G_M_L * W * k + lc + pitch * (n - 1)
        return dict(bw=bw, st=st, tc=tc, sm=sm, mc=mc, sl=sl, lc=lc, pitch=pitch, gap_tm=gap_tm,
                    total=total, lines=lines, k=k)

    def render(self, spec, W, H, rule=False, latar=255, dakwat=0):
        u = self.ukur(spec, W, 1.0, rule)
        if u['total'] > HAD_BLOK * H:
            u = self.ukur(spec, W, HAD_BLOK * H / u['total'], rule)
        im = Image.new('L', (W, H), latar)
        d = ImageDraw.Draw(im)
        x0 = (W - u['bw']) / 2
        y = (H - u['total']) / 2
        self.draw_line(d, spec['judul'], x0, y, u['st'], dakwat)
        y += u['tc'] + u['gap_tm']
        self.draw_line(d, spec['utama'], x0, y, u['sm'], dakwat)
        y += u['mc'] + G_M_L * W * u['k']
        for l in u['lines']:
            self.draw_line(d, l, x0 + 0.006 * W * u['k'], y, u['sl'], dakwat)
            y += u['pitch']
        return im, dict(skala_blok=round(u['k'], 3), blok_tinggi=round(u['total'] / H, 3),
                        jidar_atas=round((H - u['total']) / 2 / H, 3))


def semak_ayat(spec, had):
    """Pulang senarai sebab tolak (kosong = lulus). had dari resipi.json."""
    s = []
    n = len(spec.get('senarai', []))
    if str(n) not in had['senarai']:
        return [f'bilangan item {n} bukan {sorted(had["senarai"])}']
    j, u = spec['judul'], spec['utama']
    if not j.startswith(f'{n} '):
        s.append(f'judul mesti mula dengan "{n} "')
    if not had['judul'][0] <= len(j) <= had['judul'][1]:
        s.append(f'judul {len(j)} aksara (had {had["judul"]})')
    if not had['utama'][0] <= len(u) <= had['utama'][1]:
        s.append(f'kata utama {len(u)} aksara (had {had["utama"]})')
    m = had['senarai'][str(n)]
    for i, x in enumerate(spec['senarai']):
        if len(x) > m:
            s.append(f'item {i+1} {len(x)} aksara (had {m})')
    for t in [j, u] + spec['senarai']:
        if t != t.upper():
            s.append(f'bukan huruf besar: {t}')
            break
    return s
