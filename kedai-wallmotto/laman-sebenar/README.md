# Laman sebenar wallmotto.com (18 Dis 2026)

Kedai demo dipindah ke wallmotto.com melalui REST WordPress/WooCommerce sahaja (tiada PHP dijalankan di pelayan).

1. Tema: `dist/kedai-fable11.zip` (v0.11.1) dimuat naik pemilik di wp-admin (Appearance > Themes > Upload). Kadence dipasang automatik sebagai induk.
   `inc/live.php`: tetapan tema + medan checkout boleh diubah melalui `/wp/v2/settings`; noindex + robots.txt Disallow selagi WooCommerce "Coming soon" hidup.
2. `pindah.py tetapan atribut produk halaman` (sebelum tema aktif), `pindah.py tema` (selepas tema aktif). Perlu WP_URL, WP_USER, WP_APP_PASSWORD.
   Keadaan (ID media/produk/halaman) disimpan di `/mnt/project-files/kedai-web/laman-sebenar/keadaan.json`; boleh diulang.
3. `troli_checkout.json` = kandungan blok troli + checkout, dijana `php trolicheckout.php` daripada `persediaan/setup_pages.php`.

Tidak dipindah: `f11-test-tools.php` (bayaran ujian, emel ke fail) dan fail digital CONTOH 1/10 saiz. Variasi Digital belum ada fail: WAJIB lampir fail sebenar sebelum lancar.

## v0.11.3 (18 Dis, thread Printify 1): penyambung jejak Printify
`inc/printify.php`: cron WP setiap jam baca `GET /v1/shops/<shop>/orders.json` (limit 50, maks 20 halaman), padan `metadata.shop_order_id` / `shop_order_label` / `external_id` dengan pesanan Woo "processing" (bukan digital, < 90 hari), salin penghantaran pertama ke `_f11_tracking_number/url/carrier` (semua dalam `_f11_tracking_all`), nota pesanan, dan status Completed bila Printify `fulfilled` (emel "shipped" keluar). Token: `POST /wp-json/f11/v1/printify {"token":..., "sync":true}` (pentadbir; GET tidak pulangkan token). Ujian stub PHP lulus; format medan Printify sebenar disahkan bila pesanan pertama dihantar.

## v0.11.4 (18 Dis, thread Penjejak Printify 1): penjejak kos, pos, stok Printify
`inc/pf-jejak.php` (termasuk v0.11.3): cron WP sehari sekali baca `GET /v1/shops/<shop>/products.json` (kos + `is_available` setiap varian dihidupkan) dan `GET /v2/catalog/blueprints/<bp>/print_providers/<pp>/shipping/standard.json` (US, CA, REST_OF_THE_WORLD). Banding dengan semakan lepas (`f11_pfj_snap`) dan dengan jadual pos tema (`f11_ship_zones`, laluan pembekal `f11_pfj_route`: AS 8x10-18x24 = TG 234, 24x36 = Choice 99; luar AS = Choice). Emel ke `f11_pfj_email` (lalai hello@wallmotto.com) hanya bila ada perubahan / tidak tersedia / pos Printify > caj laman / ralat API bermula atau pulih. Tidak mengubah kedai. Status + log: `GET /wp-json/f11/v1/printify-jejak`; jalan sekarang: `POST {"semak":true}` (`"paksa_emel":true` untuk uji emel). Ujian: `php uji/pf-jejak/uji.php` (data API sebenar 18 Dis, 17 ujian).
