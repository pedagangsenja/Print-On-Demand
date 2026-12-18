# Laman sebenar wallmotto.com (18 Dis 2026)

Kedai demo dipindah ke wallmotto.com melalui REST WordPress/WooCommerce sahaja (tiada PHP dijalankan di pelayan).

1. Tema: `dist/kedai-fable11.zip` (v0.11.3) dimuat naik pemilik di wp-admin (Appearance > Themes > Upload). Kadence dipasang automatik sebagai induk.
   `inc/live.php`: tetapan tema + medan checkout boleh diubah melalui `/wp/v2/settings`; noindex + robots.txt Disallow selagi WooCommerce "Coming soon" hidup.
2. `pindah.py tetapan atribut produk halaman` (sebelum tema aktif), `pindah.py tema` (selepas tema aktif). Perlu WP_URL, WP_USER, WP_APP_PASSWORD.
   Keadaan (ID media/produk/halaman) disimpan di `/mnt/project-files/kedai-web/laman-sebenar/keadaan.json`; boleh diulang.
3. `troli_checkout.json` = kandungan blok troli + checkout, dijana `php trolicheckout.php` daripada `persediaan/setup_pages.php`.

Tidak dipindah: `f11-test-tools.php` (bayaran ujian, emel ke fail) dan fail digital CONTOH 1/10 saiz. Variasi Digital belum ada fail: WAJIB lampir fail sebenar sebelum lancar.
