# Enjin Periodik v1.0 (15 Dis 2026)

Poster "The Periodic Table of X". Satu fail topik → poster landskap 3:2 dan potret 2:3 dalam 3 tema warna.

```
python3 periodik.py semak topik/coffee.json
python3 periodik.py jana  topik/coffee.json --keluar <folder> [--tema cerah,gelap,boho] [--susun L,P] [--sisi 2400]
```

`--sisi` = piksel sisi pendek (2400 = sampel, 7200 = cetak 24x36 in pada 300 DPI). Kod keluar: 0 lulus · 1 semakan GAGAL · 2 DITOLAK.

## Fail topik (`topik/<nama>.json`)

`id`, `kicker`, `judul`, `slogan` (pilihan, ≤ ~30 aksara) dan `kumpulan`: senarai `{nama, unsur: [[simbol, nama], ...]}`.
Jumlah unsur mesti 60. Susunan paling kemas bila saiz kumpulan = 10, 8, 8, 8, 8, 10, 8 (kumpulan terakhir = baris terasing di bawah).

## Yang tetap dalam enjin

- Grid: L = 12 lajur (2 menara 5 petak di kiri dan kanan, 8 lajur tengah 4 petak, baris terasing 8 petak, legenda di kiri bawah); P = 8 lajur (blok kiri + kanan 10 petak, 4 baris penuh, baris terasing, legenda di bawah).
- Setiap petak: nombor (ikut urutan baca), simbol, nama (1 atau 2 baris). Warna ikut kumpulan.
- Font: Inter (OFL) dari `$PERIODIK_FONT` (lalai `/mnt/project-files/fonts`). Font tidak dikomit.
- Tema `cerah`, `gelap`, `boho`: 8 warna kumpulan setiap satu.

## Semakan automatik

Bilangan unsur, simbol 1-2 huruf dan tidak berulang, simbol diambil dari huruf nama, nama tidak berulang, kontras teks petak ≥ 4.5 (WCAG AA), nama muat dalam petak, judul / slogan / legenda muat. Yang tidak muat = DITOLAK, enjin tidak mengecilkan sendiri (kecuali judul, sehingga 60%).

Fakta topik (cth. jenis kopi) TIDAK disemak enjin: semak sendiri sebelum jual.
