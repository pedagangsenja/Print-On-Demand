# Printify (Printify 1, 18 Dis 2026)

Kedai Printify "Wallmotto" (id 30179103, saluran WooCommerce, Connected ke wallmotto.com). Tiada plugin Printify (K9).

## Fail cetak 8 design demo
Folder cetak seed dipadam 14 Dis, jadi dijana semula dengan enjin asal setiap seed (`jana8.sh`: r18/r19/r22+tekstur/r24+komposit/r27/resipi v1.2) -> `bleed.py` (+9 px bleed warna latar, JPG q95, 300 dpi, sRGB).
- TG (+18 px = placeholder Today's Graphics): `/mnt/project-files/printify/cetak/<ID>/`
- Choice (inci x 300 tepat, bleed dipotong): `/mnt/project-files/printify/cetak-choice/<ID>/`
- QC `semak_fail_cetak.py`: 80/80 LULUS (log `qc/log-cetak/log-cetak-printify8-*18dis.json`).
- Banding: 2:3 baharu lawan poster lama beza maks 16/255 (hingar JPG); 40 saiz lawan thumbnail saiz laman: 0% piksel beza > 60 (`banding.py`, `banding_saiz.py`). sha256 berubah (versi Chromium/PIL), rupa sama.

- **25 Dis: 80 JPG cetak dalam dua folder di atas DIPADAM** (Azim: jangan simpan). Salinan hidup = Media Library Printify; rekod sha256 + ID: `/mnt/project-files/printify/cetak-dipadam-25dis.json`. Jana semula bila perlu: `jana_semula.sh <18|19|22|24|26|27|S03|S04>` (salin dahulu `SD010/banding-rujukan/resipi/enj` ke `/tmp/ct/eng`) -> `bleed.py` -> `printify_bina.py potong`. Diuji 25 Dis: 80/80 sama piksel. Design baharu: muat naik ke Printify, semak, kemudian padam salinan tempatan.

## Produk Printify
`printify_bina.py potong|muat|cipta|sku|semak`; keadaan (ID imej, produk, SKU) di `/mnt/project-files/printify/keadaan.json`.
- Setiap design = 2 produk bp282 TIDAK diterbit: Today's Graphics (234) + Printify Choice (99), 5 saiz, harga K5.
- SKU variasi Woo (Unframed): 8x10-18x24 = SKU TG; 24x36 = SKU Choice (K5c). Digital tiada SKU.
- JANGAN tekan Publish di Printify: ia akan cipta produk Woo pendua.
- SKU dalam respons POST products kosong; baca semula dengan GET.

## Had diketahui
- Woo variasi hanya satu SKU, jadi pesanan luar AS tetap bawa SKU TG (TG hantar AS sahaja). K10b: tukar ke produk Choice (`sku_choice` dalam keadaan.json) sebelum Submit (Order submission = Manual).

## Sumber pek digital (18 Dis)
`digital.py` -> `/mnt/project-files/kedai-web/laman-sebenar/cetak/<slug>/<slug>-<suffix>.jpg` (nama ikut `persediaan/setup_digital.php`): 4 fail = fail cetak Choice; A 7016x9933 dirender baharu dengan salinan enjin yang senarai saiznya ditukar ke A sahaja (r22/r24: potong (9,9) dari bleed kerana tinggi viewport tersasar 6 px). ZIP dibina thread Pindah kedai.
