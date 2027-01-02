# Wallmotto: kedai demo penuh (WordPress Playground)

Buka pautan ini dalam Chrome, Edge atau Safari (komputer lebih baik):

https://playground.wordpress.net/?blueprint-url=https://raw.githubusercontent.com/pedagangsenja/Print-On-Demand/claude/project-thread-60hb5s/kedai-wallmotto/blueprint.json

Kali pertama mengambil masa 1 hingga 2 minit (WordPress, WooCommerce 11.3.1, Kadence 1.6.0.2 dan tema Fable 11 dipasang dalam pelayar).

## Apa yang berfungsi
- Laman penuh: utama, kedai, 8 produk contoh, troli, checkout, halaman maklumat, carian, 404.
- Beli: pilih Digital atau Unframed print, Pay dengan "Test payment" (tiada wang bergerak), halaman terima kasih, muat turun fail contoh (JPG + ZIP, 1/10 saiz sebenar).
- Admin: anda sudah log masuk sebagai admin (bar hitam di atas). Pesanan di WooCommerce > Orders, produk di Products.

## Pos seluruh dunia (v0.7.0, keputusan pemilik 13 Dis 2026)
- Satu sumber kadar: `f11_ship_zones()` dalam `tema/kedai-fable11/inc/data.php` (zon `us` dan `intl`). Zon `intl` = kadar rasmi API Printify 13 Dis 2026 untuk poster bp282, pembekal Printify Choice, REST_OF_THE_WORLD: $12.19 cetakan pertama (24×36 $13.19), tambahan $2.99 (24×36 $4.99). Kanada ($12.09) digabung ke kadar ini. Bingkai tiada kadar luar AS.
- Negara yang tidak dihantar: `f11_no_ship_countries()` (CU, IR, KP, RU, UA; senarai separa, semak dengan Printify sebelum lancar).
- Troli: blok Cart WooCommerce 11.3.1 tiada kalkulator pos, jadi `[f11_shipto]` (pilih "Shipping to") menukar negara dalam stor troli; senarai negara diisi `cart.js` daripada `window.f11ship` kerana blok Cart membuang atribut `value` pada `<option>`.
- Tempoh luar AS: `f11_eta_days['intl']` = 12 hingga 37 hari bekerja (dipapar "2 to 8 weeks"); nilai contoh.
- BELUM: VAT EU/UK, banner cookie, pembekal untuk pesanan luar AS (Today's Graphics hanya hantar ke AS).

## Had
- WordPress berjalan DALAM pelayar anda (WebAssembly). Tiada pelayan, tiada orang lain boleh melihat.
- Muat semula atau tutup tab = semua data kembali asal (pesanan, perubahan admin hilang).
- Emel tidak dihantar. Stripe/PayPal belum disambung. Harga, pos dan tarikh sampai = nilai contoh.

## Fail
- `blueprint.json`: resipi pemasangan yang dibaca oleh Playground.
- `tema/kedai-fable11/`: tema anak Kadence (fon Jost + Instrument Sans, OFL; lesen di `assets/fonts/OFL.txt`). Logo bayaran di `assets/img/pay/`: Visa, Mastercard, Amex, PayPal dari koleksi SVG Repo "payment-icons" (muffinresearch, PD); Apple Pay dari koleksi "company-logo" (lesen Logo). Kredit "Icons from SVG Repo" di kaki laman.
- `persediaan/`: skrip PHP tetapan kedai + produk contoh, gambar produk (mockup seed yang lulus QC 3 lapis + design rata; JANGAN guna gambar pratonton gaya sebagai mockup), fail digital contoh, `f11-test-tools.php` (DEMO SAHAJA, jangan pasang di laman sebenar).
- `dist/*.zip`: dibina oleh `bina.sh`. Selepas ubah `tema/` atau `persediaan/`, jalankan `./bina.sh` dan komit zip baharu.

## Dua semakan wajib (11 Dis 2026)
1. `semak_gambar.py` (dipanggil oleh `bina.sh`): bina dibatalkan jika ada gambar dalam `persediaan/img/` yang tiada dalam `gambar-sumber.json`. Gambar hanya boleh didaftar jika mockupnya LULUS 3 lapis dalam log QC (`python3 semak_gambar.py daftar <slug> <id QC> <poster rata>`). Gambar pratonton gaya tidak boleh masuk.
2. `uji/semak_halaman.js` (jalankan atas demo tempatan sebelum beri pautan): buka laman utama, kedai dan setiap produk pada telefon + desktop; GAGAL jika mana-mana gambar terpotong lebih 40%, AMARAN 25-40% (semak mata); simpan gambar skrin galeri dan "In your space" untuk ditengok satu per satu.

## Peraturan halaman produk (v0.4.0, 11 Dis 2026)
- **Design rata boleh zum (wajib setiap produk):** `persediaan/img/<slug>-flat.webp` = design tanpa bingkai dan tanpa mockup, 1200×1800 (zum jelas, tidak cukup untuk cetak percuma; Audit Web 5). Di galeri ia ada lencana "Zoom"; klik / ketik buka paparan penuh, ketik lagi untuk besarkan (cubit di telefon). `semak_gambar.py` menolak design rata yang lebarnya bukan 1200 px, bukan nisbah 2:3, atau bukan dari folder `/poster/`. `semak_halaman.js` gagal jika produk tiada pautan zum, gambar zum < 1200 px, atau zum tidak membesar.
- **Nota ilustrasi:** satu ayat di bawah galeri (gambar untuk ilustrasi, bingkai tidak termasuk, warna cetak boleh berbeza sedikit) dengan pautan ke size guide.
- **Maklumat ikut format:** butiran akordion ditanda `data-f11-show`. Pilih Digital = hanya maklumat fail (tiada kertas, pos, tiub); pilih Unframed = hanya maklumat cetakan. `semak_halaman.js` gagal jika teks cetakan muncul dalam mod Digital atau sebaliknya. Laci troli: troli digital sahaja tunjuk "no shipping".

## Galeri 7 mockup, Imej utama sebagai gambar utama (v0.5.0, 11 Dis 2026)
- Setiap produk: `<slug>-mockup.webp` = gambar utama, WAJIB templat "Imej utama" (crop, ID berakhir `-C`); `<slug>-mockup-2..4.webp` = pandangan dekat; `-5..7` = pandangan jauh (bilik). Susunan galeri: gambar utama, design rata (zum), 6 mockup, carta saiz. "In your space" dan hero laman utama guna mockup pandangan jauh.
- Daftar satu mockup: `python3 semak_gambar.py daftar-mockup <slug> <n> <id QC>` (n = 1-7). `semak_gambar.py` gagal jika produk tidak ada tepat 7 mockup lulus QC 3 lapis, gambar utama bukan Imej utama, atau ada mockup berulang.
- `uji/semak_halaman.js` (semakan 5): galeri mesti ada 7 mockup, slaid pertama = gambar utama, setiap slaid dimuat, thumbnail ikut slaid.
- Templat: poster gelap hanya atas templat lulus ujian hitam; poster cerah hanya atas templat yang ditengok dengan poster cerah (sesetengah templat menampakkan garisan seperti mat). Senarai: `/mnt/project-files/qc/templat-imej-utama-ujian-11dis.json`; log QC: `log-wallmotto-galeri-11dis.json`.

## Pembaikan Audit Web 2 (v0.8.0, 13 Dis 2026)

Lulus Azim 13 Dis 8:52 AM (A38). Telefon dahulu.
- Halaman produk telefon: slaid galeri 80% lebar (slaid seterusnya nampak), thumbnail 44 px, butang "Save" di penjuru gambar. Pada skrin 390×664: harga di 499 px, pilihan Format habis di 632 px (dahulu 612 dan 683+).
- Bayaran: satu sumber `f11_pay_methods()` (lalai PayPal sahaja; tapis `f11_pay_methods` bila kaedah lain disambung). Logo kad dan Apple Pay dibuang.
- Troli + checkout: baris pertama jaminan = tarikh sampai (AS) atau "2 to 8 weeks" (luar AS). Checkout digital: "Billing details".
- `/track-order/` (`[f11_track]`: nombor pesanan + emel) dan `/my-account/` tanpa log masuk dihala ke situ. Di hos sebenar: tambah had cubaan (rate limit).
- Carian + Sort by 16 px (iOS tidak zum), butang "Choose a format" bergaris jade, menu telefon ada 7 pautan bantuan, pautan "Cookie settings" di kaki laman (panel pilihan; ukuran belum disambung), satu `<main>` sahaja.
- Mockup: T300-14-C / T300-14 (Delete saiz, audit 12 Dis) diganti 5 mockup baharu, log `qc/log-mockup/log-wallmotto-ganti-13dis.json`. Hero laman utama = `start-where-you-are-mockup-7` dengan `object-position:50% 0` supaya poster nampak penuh.
- `uji/semak_halaman.js` + `statik/semak_halaman_statik.js`: semakan thumbnail kini ikut kedudukan slaid (bukan lebar trek).

## Pratonton saiz hidup (v0.9.0, 14 Dis 2026)
Keputusan pemilik 14 Dis 2026 (thread Saiz 1, "ya"): di bawah pemilih saiz, carta skala sofa 7 kaki diisi design SEBENAR setiap saiz, bukan kotak kosong.
- `persediaan/img/<slug>-saiz-<saiz>.webp` (5 setiap produk) = 5 fail cetak Printify yang sama dengan imej semua saiz, bleed dibuang, 14 px setiap inci (24×36 = 336×504). Jana + daftar: `python3 semak_gambar.py daftar-saiz-5 <slug>` (perlu `daftar-saiz` dahulu). `semak_gambar.py` gagal jika produk tiada 5 thumbnail, nisbah lari, atau fail cetaknya bukan fail dalam log imej saiz. setup.php mendaftar media `<slug>-poster-size-<saiz>.webp` (bukan slaid galeri).
- Tema: `f11_sizechart( ..., $imgs )` melukis `<image>` setiap saiz (nisbah fail = nisbah kotak, jadi tiada regangan; `preserveAspectRatio` slice); `f11_size_images()` cari 5 media itu (WordPress boleh tambah `-1` pada nama fail). Blok `.f11-sizeprev` di bawah pemilih saiz: kotak dipilih bergaris tebal, yang lain dipudarkan 40%, kapsyen `Shown: 11×14 in (27.9 × 35.6 cm)` (product.js, `sizes[].cm`), pautan zum ke imej semua saiz. Carta "In your space" dan slaid carta galeri guna gambar yang sama.
- `uji/semak_halaman.js` semakan 6: 5 design dimuat, klik 24×36 dan 8×10 menukar kotak diserlah + kapsyen, pautan zum ada; gambar skrin `*-saiz-hidup.png`.
- `semak_gambar.py`: rekod QC dipadankan dengan laluan fail mockup (`cari_qc(id, sumber)`), kerana ID QC berulang antara versi design (SD019A v1/v2 "SD019-S01-T240-94"); sebelum ini gate gagal walaupun fail laman tidak berubah.
- Uji tempatan 14 Dis: dua semakan wajib LULUS 8 produk telefon + desktop (WordPress 7.2 tempatan melalui `@wp-playground/cli` dengan zip tempatan: `--wp=http://127.0.0.1:8899/wordpress-7.2.zip`, blueprint tanpa `$schema`/`preferredVersions`, Kadence `targetFolderName: kadence`; downloads.w.org dan playground.wordpress.net disekat dalam sesi).

## Pembaikan Test Drive Web 1 (v0.8.1, 13 Dis 2026)

13 dapatan thread Test Drive Web 1 (lulus pemilik 13 Dis 11:37 AM). Skrip ukur + ulang: `/mnt/project-files/kedai-web/test-drive-1/skrip/` (`sahkan.js`, `pay.js`).
- 13 Ketikan "Pay" hilang: bila kursor masih dalam kotak alamat, ketikan mengeluarkan fokus, WooCommerce mengira semula dan mematikan butang seketika, klik jatuh pada bekas di belakangnya. `cart.js` kini mengingat ketikan (jari turun + naik atas butang tanpa klik sampai) dan menekan butang sekali bila ia hidup semula. Ulang `RESIZE=1 MIX=1 node pay.js MY 0 3 state`: gagal 3/3 sebelum, 0/6 selepas; satu POST checkout setiap ketikan.
- 1 + 2 Statik: `statik.py` dahulu mencari `<main class="f11-doc__main">` (sejak v0.8.0 ia `<div>`), jadi cart.html/checkout.html jadi salinan About. Kini ganti div seimbang + `assert`. `rangkak.py` menukar pautan akar dalam kandungan (`/faq/#change`). `uji.js` gagal jika ada pautan mati atau isi troli/checkout salah.
- 3 + 4 + 5 Checkout: margin atas medan pertama dikunci (WooCommerce buang margin `:first-child`), State + Postcode selebar penuh di telefon (desktop 60/40), padding fokus 24 px WooCommerce ditindih.
- 6 Produk telefon: slaid galeri `clamp(220px,40svh,80%)` (skrin <= 620 px tinggi: 37svh), cip Format 52 px. Butang beli 390×664: 583-637 px; 375×600: 540-594 px.
- 7 Penapis: `site.js` ambil halaman di latar dan ganti senarai + pilihan (panel kekal terbuka, URL dikemas `replaceState`), butang "Show N designs". Tanpa JS pautan biasa masih berfungsi.
- 8 "Adding…" + gelang berpusing pada butang sibuk. 9 butang kuantiti troli 44×44 px. 10 placeholder "Search by word or theme", jalur kategori pudar di hujung kanan. 11 menu telefon bermula "All posters". 12 laci troli desktop setinggi isi. Dialog zum pudar masuk 180 ms.
- v0.8.2 (uji semula Test Drive, lulus pemilik 13 Dis 12:42 PM): skrin < 360 px label "Sort by" disorok daripada mata supaya pilihan tidak terpotong (320 px: perlu 71, ruang 131); `statik.py` buang `aria-current` "Our studio" dalam cart.html/checkout.html dan `uji.js` menyemaknya. Tidak dibaiki (dibiarkan): butang − / + troli 2 px tak sejajar dengan Remove.

## Harga baharu (v0.9.1, 15 Dis 2026)
- Unframed 8x10 $27.90, 11x14 $29.90, 16x20 $34.90, 18x24 $37.90, 24x36 $49.90; digital 5 fail $9.90 (Azim lulus 15 Dis, thread Harga 1). Sumber: `persediaan/setup.php` `$prices` + varian digital, nota kedai `archive-product.php`.
- `semak_gambar.py` kini GAGAL kerana folder fail cetak seed dipadam 14 Dis (`/mnt/project-files/resipi/seed/cetak-dipadam-14dis.txt`), bukan kerana gambar berubah. Untuk v0.9.1, `dist/persediaan.zip` hanya dikemas kini `setup.php` (gambar sama dengan v0.9.0 yang lulus). Jana semula fail cetak atau kemas kini log sebelum tambah gambar baharu.

## Pembaikan Audit Web 3 (v0.10.0, 15 Dis 2026)
Azim lulus 15 Dis 10:59 AM ("Lulus, Nama Azim, Malaysia"): cadangan 2, 3, 4, 5, 6, 9, 11 audit 14 Dis.
- **Ayat pos 24×36 (4):** laci troli (`functions.php` `shipNote`) dan baris troli (`inc/checkout.php`) tidak lagi janji "$7.39 / $12.19" bila ada 24×36; troli sentiasa tunjuk jumlah tepat.
- **Tempat cetak ikut negara (5):** `f11_print_origin( $zone )` dalam `inc/data.php`. "Printed in the USA" hanya untuk pesanan AS; luar AS = "Printed to order by our print partner." (troli, checkout, terima kasih, emel, jejak pesanan, jalur atas, kaki laman, FAQ, Shipping).
- **Terms, Privasi, About (2 + 3):** About sebut Azim, Malaysia; Terms §10 "governed by the laws of the United States" (Azim 15 Dis 12:17 PM: "Terms tu ikut usa"; negeri belum dinamakan, bukan nasihat guaman); Privasi ikut PayPal sahaja.
- **Kandungan produk + kongsi (6):** `persediaan/setup.php` setiap produk ada `$words` (ayat pada poster, disalin dari design rata) + `$about` (huraian unik); blok "About this design" (`f11_product_about`); `inc/seo.php` = meta description, og:title/description/image, twitter:card, harga produk, favicon (`assets/img/favicon-*.png`, `apple-touch-icon.png`). Tambah produk baharu = WAJIB isi `$words` + `$about`.
- **Slaid "What you get" (9):** lukisan garis SVG (`f11_whatyouget`) sebagai slaid terakhir galeri + thumbnail; bukan mockup, tiada gambar baharu. `semak_halaman.js` semakan 5 masih lulus (slaid `--chart` tidak dikira mockup).
- **Kecil (11):** kredit ikon dipindah dari About ke Terms §7; zum poster putih ada latar kelabu + garis tepi; carian kosong (`?s=`) dihala ke kedai.
- Zip `dist/` dibina tanpa pintu gambar atas sebab sama dengan v0.9.1 (fail cetak seed dipadam 14 Dis); `git status persediaan/img` = tiada perubahan gambar.

## v0.10.1 (16 Dis 2026)

- Laci troli "Added to your cart": bila pentadbir log masuk (bar admin WordPress), tajuk laci tertutup di bawah bar. Kini laci mula di bawah bar (32 px desktop, 46 px tablet). Pembeli biasa tidak terjejas. Diuji desktop 1366, tablet 700, telefon 390.

## v0.11.11 (19 Dis 2026): satu pratonton saiz sahaja
Keputusan pemilik 19 Dis ("ya", thread Saiz Laman 1): carta saiz kedua di bawah galeri ("Below, all five sizes are drawn to the same scale", bahagian "In your space") DIBUANG; pratonton saiz hidup `.f11-sizeprev` di bawah butang saiz kekal. Desktop: tajuk "In your space" kini di atas gambar (lajur 709 px). Diuji WordPress 7.2 tempatan (wp-cli + sqlite, `/wordpress`): semak_halaman LULUS 8 produk telefon + desktop. Zip: `/mnt/project-files/kedai-web/tema/kedai-fable11-v0.11.11.zip` (ganti v0.11.10).

## v0.11.12 (19 Dis, Audit Web 3 pembeli)
Pemilik "ya baiki" 19 Dis 9:10 PM. Kotak cookie lawatan pertama = jalur nipis di bawah (tidak tutup tajuk/harga). Halaman produk ikut format (`data-f11-fmt` pada `.f11-pdp`): mod Digital tukar nota gambar, tajuk cadangan "More designs to download" + butang Digital $9.90. Buang ulangan "frame not included" dalam What you get; jalur jaminan tanpa baris emel (ada di kaki laman). Kad produk "Print from $27.90 / Digital download $9.90". Pautan #change/#paper buka jawapan FAQ. Placeholder 404 "Search posters". Label carta Size guide 21 px di telefon. Ayat kertas: museum-grade + archival pigment inks (Printify blueprint 282, rasmi). Uji WordPress tempatan (/tmp/wp, wp-cli + sqlite): semak_halaman LULUS 8 produk, 0 ralat PHP. Zip: `/mnt/project-files/kedai-web/tema/kedai-fable11-v0.11.12.zip` (ganti v0.11.11).

## v0.11.13 (20 Dis, audit semula selepas v0.11.12)
Pemilik 20 Dis 6:45 AM: "verify dan kalau perlu audit sekali lagi". Telefon: blok "From the studio" di hujung halaman produk dibuang (ayat + emel sama dengan kaki laman tepat di bawahnya; desktop kekal, mod Digital tanpa "printed to order on matte poster paper"). "Three prints ship for $11.37 in the US" (laman utama + jubin senarai; angka itu kadar AS). "What you get" sebelum pilih format tidak lagi ulang ayat bingkai (nota gambar sudah sebut). Laman utama telefon: gambar hero 390/260 + ayat pengenalan disorok supaya butang "Shop our picks" masuk skrin pertama walaupun jalur cookie ada (dahulu y 682 daripada 664). Uji tempatan (/tmp/wp): semak_halaman LULUS 8 produk (amaran hero 33%, poster nampak penuh, disemak mata), 0 ralat JS/PHP. Zip: `/mnt/project-files/kedai-web/tema/kedai-fable11-v0.11.13.zip` (ganti v0.11.12).

## v0.11.14 (21 Dis): borang Contact disekat MailChannels
20 Dis 16:37 UTC MailChannels (penapis emel keluar Hostinger) menyekat emel borang "[Wallmotto] Something else" sebagai "Spam Content" (txid 0b7304c40d525d28). SPF/DKIM/DMARC wallmotto.com sah. Baiki: widget Cloudflare Turnstile pada borang Contact (kunci plugin Simple Cloudflare Turnstile; tanpa kunci borang tetap jalan), mesej dengan lebih 2 pautan dibuang senyap (tiada emel), subjek "[Wallmotto] Contact form: <topik>", isi berlabel + Content-Type text/plain UTF-8, JS reset token selepas gagal. Uji stub 10/10 + lukisan borang. Zip: `/mnt/project-files/kedai-web/tema/kedai-fable11-v0.11.14.zip` (ganti v0.11.13; live masih v0.11.7, jadi zip ini turut bawa v0.11.8-v0.11.13).

## v0.11.19 (22 Dis 2026): pembaikan Audit Web 4
Pemilik "baiki semuanya" 22 Dis 6:13 AM selepas audit penuh kacamata web developer. Fail baharu `inc/kukuh.php`: REST `/wp/v2/users*` = 401 untuk pelawat (dahulu `/users/1` papar nama log masuk); pengepala HSTS, nosniff, X-Frame-Options, Referrer-Policy, Permissions-Policy; meta generator, pautan RSS dan shortlink dibuang; canonical pada `/shop/` dan kategori; URL susun / tapis dan kategori kosong = noindex; `downloads` keluar daripada sitemap; schema BreadcrumbList + WebSite; `assets/img/favicon.ico` disalin ke akar laman; PayPal FraudNet hanya di troli dan checkout; pemuat Hostinger Reach tidak dimuat. Lain: gambar utama produk di lebar 600 hingga 1023 px kini 1:1 penuh (dahulu 16:10, memotong ~37% mockup); logo Visa + Mastercard dan ayat "Pay by debit or credit card, or with PayPal." (checkout memang menawarkan kad melalui PayPal); "Arrives" ditukar "Estimated delivery"; pautan kaki laman tinggi sentuh 32 px; bar beli melekat juga di desktop; 4 kad pertama senarai dimuat terus (LCP); meta description paling panjang 158 aksara; huraian untuk Track your order; label landmark bar atas dan borang carian. Tajuk halaman TIDAK diubah (had 60 aksara pada bahagian tajuk ialah keputusan 19 Dis). Uji WordPress tempatan (`/wordpress`, wp-cli + sqlite, Woo 11.4.1): semak_halaman LULUS 8 produk, 0 ralat JS/PHP.

## v0.11.20 (22 Dis 2026): pembaikan Audit GUI 1 (G1 hingga G4)
Pemilik "ya" 22 Dis 6:52 AM selepas audit kacamata GUI developer. CSS + JS sahaja (`assets/css/f11.css` blok akhir, `assets/js/product.js`); tiada templat PHP diubah.
- G1: bar beli melekat kini naik juga apabila butang utama berada di BAWAH skrin selepas format dipilih (dahulu hanya selepas ditatal melepasi butang; pada desktop butang jatuh ke y 1032 px selepas pilih Unframed). Pada lawatan pertama bar itu duduk di atas jalur cookie, bukan di belakangnya.
- G2: slaid galeri desktop 1:1 (dahulu 4:5 dengan `object-fit:cover` yang memotong ~20% lebar mockup segi empat sama).
- G3: semua gambar bilik boleh zum. `product.js` membalut slaid yang hanya ada `<img>` dengan pautan `.f11-zoom` ke fail saiz penuh; lebar zum dihadkan kepada piksel sebenar fail (`--f11-zw`).
- G4: butang hero satu baris; 1024 hingga 1159 px bar atas guna ayat pendek; 768 hingga 1023 px hero dua lajur.
- Uji: skrip `/mnt/project-files/kedai-web/audit-gui-1/skrip/t20.js` (halaman live dengan CSS + JS tempatan diganti melalui Playwright route; 6 saiz skrin, 104 semakan).

## v0.11.21 (22 Dis 2026): pembaikan Audit GUI 1 (G5, G7, G8, G9)
Pemilik "ya" 22 Dis 6:52 AM (G5 hingga G9 satu demi satu; G6 warna jenama menunggu pemilik pilih arah).
- G7: desktop, "In your space" = sebaris gambar selebar halaman (grid; dahulu satu gambar 709 px dengan ruang kosong ~520 px di kanan). Telefon dan tablet kekal boleh dileret. Gambar itu juga boleh zum (`product.js` membalut `.f11-space__slide`).
- G9: troli kosong papar "Start with our picks" (4 produk featured, `f11_cart_picks()` dalam `inc/checkout.php`, ditulis oleh `page-cart.php`; `cart.js` buka / tutup ikut isi troli) dan pautan "Continue shopping" kedua disorok bila troli kosong. Desktop: ruang bawah troli 136 px jadi 72 px.
- G8: kepala ringkas melekat (`site.js` blok akhir + `f11.css`). Selepas kepala asal keluar skrin, baris atas (menu, logo, carian, troli) jadi `position:fixed`; muncul bila skrol ke atas, hilang bila skrol ke bawah. Tinggi asal diganti `padding-top` (`--f11-hh`) supaya halaman tidak melompat. Telefon: kotak carian disorok dalam kepala ringkas, butang kanta membukanya. Checkout (`is-simple`) tidak terlibat. `html.f11-hs` menurunkan panel sisi melekat (`f11-pages.css`).
- G5: skala saiz fon dikemas: 27 saiz (banyak separuh piksel) jadi 14: isi 12, 13, 14, 15, 16, 18 (+ 11 untuk lencana troli); tajuk 20, 22, 24, 28, 32, 38, 48. Peta: 12.5→13, 13.5→14, 14.5→15, 15.5→16, 16.5→16, 17→18, 19→20, 21→20, 25→24, 26→24, 30→28, 34→32, 36→38, 40→38. Teks kaki laman 14 px (15 px mematahkan pautan pada 1024 px). Saiz baharu mesti diambil daripada skala ini.
- Uji: `/mnt/project-files/kedai-web/audit-gui-1/skrip/` = `g7.js`, `g8.js`, `g9.js` (BASE=http://127.0.0.1:8080 untuk laman tempatan), `g5snap.js` + `g5diff.py` (banding tinggi setiap elemen berteks sebelum / selepas, 19 keadaan halaman x 6 lebar), `t20.js`.

## v0.11.23 (22 Dis 2026): Audit Akaun 2 (N15)

- `functions.php`: `DISALLOW_FILE_EDIT` ditakrif (jika belum) supaya Theme File Editor dan Plugin File Editor dalam wp-admin ditutup. Kemas kini tema melalui REST `f11/v1/tema` dan kemas kini plugin tidak terjejas. Jalan sandaran lama (edit fail melalui editor wp-admin) tidak lagi tersedia.

## v0.11.22 (22 Dis 2026): pembaikan Audit GUI 1 (G10, G11, G13)
Pemilik "ya" 22 Dis 7:59 AM.
- G10: cadangan semasa menaip dalam kotak carian (`site.js` blok akhir, `.f11-sug` dalam `f11.css`). Sumber: Store API `wc/store/v1/products?search=` (awam, 5 poster), selepas 2 huruf, tunda 180 ms. Papan kekunci: anak panah, Enter, Esc; `role=combobox` + `listbox`. Harga sengaja tidak dipapar (kad produk papar harga cetak dahulu, keputusan v0.11.12).
- G11: ringkasan checkout, nama item tidak lagi diregang (`flex-grow:0`), jadi variasi duduk terus di bawah nama. Ringkasan desktop memang sudah melekat (`is-sticky`); dapatan audit itu salah.
- G13: gambar kecil galeri `loading=eager`, `fetchpriority=low`, `sizes` ikut kotak sebenar (64 px; carta saiz 110 px, jadi DPR 2 ambil fail 300 px, bukan 150 px). Gambar hover kad disemak: sudah tajam (fail 1234 px pada DPR 2).
- G12 (ruang ~90 px atas butang Send borang Contact): bukan pepijat. `.f11-form__ts{min-height:65px}` ialah tempat widget Cloudflare Turnstile; hos itu disekat dalam sesi ujian, jadi ruang nampak kosong.
- Uji: `g10.js`, `g11b.js`, `g13b.js` dalam `/mnt/project-files/kedai-web/audit-gui-1/skrip/`.

## v0.11.66 hingga v0.11.68: aliran automatik (28 Dis 2026)

Pemilik "U1 sampai U8 boleh buat dahulu" 28 Dis 5:31 AM MYT (audit aliran 27 Dis).

- `inc/pf-hantar.php`: pesanan dibayar -> satu pesanan Printify melalui API, dalam masa kira-kira seminit. TIDAK dihantar ke pengeluaran: pemilik tekan Submit di Printify. Peta SKU ikut kod dalam tajuk produk Printify (`[SD045A-0023]`); sejak 2 Jan 2027 SKU kedai = SKU Printify = SKU kita sendiri (`SD045A-0023-PST-1824`); selepas tambah produk, `POST f11/v1/printify-hantar {"peta":true}`. Webhook WooCommerce milik Printify (id 1) = paused, jangan hidupkan semula (pesanan jadi berganda).
- `inc/pp-jejak.php`: nombor penjejakan ke PayPal. `inc/ringkas.php`: ringkasan 8:00 pagi MYT ke emel kedai. `inc/semak.php`: semakan 7:20 pagi MYT merangkumi semua halaman, produk, SKU dan troli.
- **Tambah produk:** `produk/tambah_produk.py <set.json> <folder kerja> muat|cipta|media|woo|terbit|semak` (cara guna di kepala fail; contoh set: `produk/set-28dis.json`). Tema: tambah warna baharu dalam `$sw` (`inc/list.php`) dan kata carian dalam `inc/carian.php`.
- **Sumber tema = cawangan utama** (`claude/intelligent-shannon-xkg48z`) sejak 28 Dis. Ubah di sini, naikkan versi (`style.css` + `F11_VER`), komit, kemudian pasang melalui `f11/v1/tema`.

## v0.11.69: kemasan untuk Google, G3 (28 Dis 2026)

Pemilik "buat G3 dahulu" 28 Dis 1:10 PM MYT (thread Naikkan Wallmotto di carian Google).

- **Schema (`inc/google.php`):** design rata (`-poster-design`) jadi gambar pertama ProductGroup dan gambar setiap variasi; mockup bilik selepasnya. `og:image` dan susunan galeri di halaman tidak berubah. Suis undur tanpa pasang tema: tetapan REST `f11_schema_rata` = false.
- **Alt mockup kedua dan ketiga:** kini alt tulisan tangan lampiran itu (medan `alt` dalam set produk, tiga ayat setiap produk). Jangan biarkan kosong: tanpa alt itu, kedua-dua gambar jatuh semula ke satu ayat umum yang sama.
- **Tanda AI (`inc/tanda-ai.php`):** fail `*-poster-framed-vN-N.webp` ditanda sendiri semasa muat naik dengan XMP `Iptc4xmpExt:DigitalSourceType` = `compositeSynthetic` (bilik janaan AI + design sendiri); piksel tidak disentuh. Gambar bilik bernama lain (laman utama, About): `POST f11/v1/tanda-ai {"ids":[...]}`. Keadaan: `GET f11/v1/tanda-ai`. Undur: `POST {"undur":true}` (fail kembali sama bait demi bait).
- **Cache:** gambar disimpan Cloudflare dan pelayar sehingga setahun. Selepas menanda fail yang SUDAH ada di laman, buang cache Cloudflare (Caching > Configuration > Purge Everything), jika tidak salinan lama terus dihantar. Muat naik baharu tidak terjejas.

## v0.11.70: alih 301 (G4) dan teks koleksi (G2) (28 Dis 2026)

Pemilik "dan G4" dan "G2 ya" 28 Dis 1:11 PM MYT (thread Naikkan Wallmotto di carian Google).

- **Alih 301 (`inc/alih.php`):** peta `f11_alih` (laluan lama ke laluan baharu), diurus melalui REST `f11/v1/alih` (GET senarai; POST `{"dari","ke"}` atau `{"senarai":[...]}`; POST `{"buang":[...]}`). Peta hanya dibaca bila WordPress sudah memutuskan 404, jadi halaman hidup tidak pernah dialih. Sasaran mesti halaman hidup yang dikenali (jika tidak, ditolak kecuali `"paksa": true`); rantai dileraikan; parameter `utm_*`, `epik`, `gclid` dibawa. Produk terbit yang dibuang tanpa pengganti direkod sendiri (jenis `auto`) ke kategorinya yang paling kecil, atau `/shop/`. Tukar slug tidak perlu peta: WordPress mengalih sendiri (diuji).
- **Teks koleksi (`inc/koleksi.php`):** setiap senarai (`/shop/` dan kategori) ada satu ayat pengenalan di bawah tajuk, bahagian "About" di bawah grid dan meta description sendiri. Sumber = `koleksi/koleksi.json`; hantar dengan `python3 koleksi/koleksi.py hantar` (REST `f11/v1/koleksi`), banding dengan `semak`. Teks hanya keluar pada halaman 1 senarai asas (bukan tapis, susun, carian). Ayat pengenalan disorok di telefon (< 600 px) supaya baris pertama poster kekal di tempat asal; bahagian About dipapar di semua skrin. Kelas CSS = `.f11-kol` (`.f11-about` sudah dipakai halaman produk).
- **Diuji:** laman ujian tempatan (alih: 11 keadaan; teks: 10 halaman), kemudian laman sebenar: Chrome 20 lebar (320 hingga 1920) dan enjin Safari 9 lebar pada 4 halaman senarai, tiada masalah baharu; kad pertama di telefon kekal y = 364.

## Peraturan katalog untuk Google (G4)

1. **URL kekal.** Slug produk tidak ditukar selepas terbit. Design dibaiki = kemas kini produk yang SAMA (gambar baharu, nama fail baharu), bukan produk baharu.
2. **Produk diganti = 301.** Tetapkan pengganti DAHULU, kemudian buang produk lama: `python3 koleksi/koleksi.py alih /product/lama/ /product/baharu/`. Tanpa pengganti, tema mengalih ke kategori (rekod `auto`); semak dengan `python3 koleksi/koleksi.py alih`. 10 produk contoh 28 Dis ikut aliran ini bila diganti.
3. **Terbit berperingkat.** Design boleh dibuat banyak (keputusan pemilik 8 Dis kekal); yang dikawal ialah kadar TERBIT ke laman. Kelompok pertama katalog sebenar paling banyak 100 produk. Selepas 14 hari, kira peratus URL kelompok itu yang diindeks (Search Console, URL Inspection): 70% atau lebih = kelompok seterusnya boleh dua kali ganda; 40 hingga 69% = saiz sama; bawah 40% = berhenti terbit dan baiki dahulu (teks unik halaman produk kini kira-kira 7%). Angka 100 / 14 hari / 70% / 40% = anggaran Claude, bukan angka Google; satu-satunya data sendiri: 8 produk asal diindeks dalam kira-kira 10 hari. Ubah bila ada data.
4. **Laporan Isnin** (tugas berjadual 8:41 AM MYT) mengira carian PEMBELI (ada kata poster, print, printable, wall art, decor, sign, canvas, framed, download, gift) berasingan daripada carian MAKSUD perkataan, peratus diindeks (sampel paling banyak 14 URL) dan rekod alih `auto`.

## Koleksi dan pilihan ayat (G2)

- **Koleksi baharu** = satu rekod dalam `koleksi/koleksi.json` (kunci slug, `nama`, `produk`, empat teks), kemudian `koleksi.py hantar`. Ditolak jika kurang daripada `min_produk` (8, anggaran Claude): halaman nipis tidak membantu carian. Teks koleksi jangan sebut nama produk, supaya kekal benar bila produk bertukar. Office (6 produk) dan Gym (5) sudah wujud sebelum peraturan ini dan dikekalkan.
- **Pilih ayat ikut bukti pembeli:** sebelum satu ayat dijadikan design, jalankan `python3 scripts/semak_ayat.py "ayat"` (data 161 kedai Etsy pakar poster ayat, 127,113 listing, ulasan 36 bulan; tiada panggilan API) dan lihat carian PEMBELI dalam laporan Isnin. Ayat yang tiada padanan langsung = tiada bukti, bukan bukti tiada permintaan. Dapatan jenis ayat (pernyataan, menenangkan, lucu lawan arahan klise) ada dalam kajian "pencetus beli" 28 Dis.


## v0.11.71: Bulk order dan Custom order (28 Dis 2026)

Pemilik minta "Bulk Order" dan "Need a custom order? Contact Us" 28 Dis 2:09 PM MYT.

- **Laluan:** borang Contact sedia ada, dua topik baharu `bulk` dan `custom` (`f11_contact_topics()`), pautan `/contact/?topic=bulk|custom` (`f11_contact_url()`). Setiap topik ada petunjuk sendiri (`f11_contact_quote_hints()`) dan medan nombor pesanan disorok. Emel masuk ke hello@ dengan tajuk "Contact form: A bulk order" atau "A custom order".
- **Tempat:** baris terakhir kotak jaminan halaman produk (`f11_buybox`), lajur Help kaki laman, dua soalan FAQ (`#bulk`, `#custom`; halaman 187 melalui REST).
- **Pulangan custom (A68, pemilik "ya" 28 Dis 2:38 PM; v0.11.72):** diganti atau dibayar balik hanya jika rosak, salah cetak atau silap kita. Ditulis di Returns (`#custom`), FAQ, Terms, petunjuk borang dan llms.txt.
- **Harga dibalas melalui emel.** Tiada diskaun, kuantiti minimum atau janji jenis custom ditulis di laman kerana pemilik belum menetapkannya. Alat pelanggan taip ayat sendiri kekal TIDAK dibina (keputusan 28 Dis pagi).

## v0.11.76: kad = mockup cantik, poster besar (29 Dis 2026)

Pemilik 29 Dis 7:08 PM MYT: "mockup depan ni utk semua dalam web saya patut mockup betul yang cantik lawa dan gambar poster size besar".

- **Kad di semua halaman** (laman utama, shop, kategori, carian, 404, cadangan, troli) kini papar gambar utama produk (mockup dekat, poster memenuhi kad), bukan design rata di atas latar kelabu. Tetikus di atas kad (desktop) = mockup terakhir (bilik jauh). Kod: `f11_card_media()` dalam `inc/product.php`.
- **Maksudnya untuk produk baharu:** gambar pertama galeri mesti mockup dekat yang paling cantik; CSS memotongnya ke 4:5 (10% setiap sisi hilang).
- Design rata kekal dalam galeri (zum) dan schema Google.
- Ujian: `uji/kad.js <base> <prefix>` (nisbah, dimuat, ketajaman, limpahan pada 7 lebar).

## v0.11.75: satu ayat satu halaman + teks khusus setiap produk (28 Dis 2026)

Pemilik "2. ya" 28 Dis 7:32 PM MYT (thread Elak ban Google dan Pinterest; dashboard A71).

- **Peraturan:** satu ayat poster = satu halaman produk; warna lain ialah pilihan dalam halaman itu. Setiap halaman ada teks khusus sekurang-kurangnya 120 perkataan (anggaran, bukan angka Google).
- **Teks:** `produk/teks.json`, dua bahagian setiap produk. `python3 produk/teks.py semak | hantar` menolak teks pendek, teks yang mengulang produk lain, perkataan yang hanya betul bagi satu format, dan ayat poster yang sudah ada halamannya. `tambah_produk.py` langkah `woo` menjalankan semakan yang sama, jadi produk baharu mesti ada teks dahulu.
- **Gaya (pemilik 8:27 PM dan 8:31 PM):** bercakap terus dengan pembeli ("you") macam kawan, saat kecil yang dikenali, tanpa "I". Teks pertama bergaya katalog sudah diganti.
- **Tempat:** meta `_f11_tentang`, dipapar oleh `f11_product_more()` di bawah "In your space". Meta dipilih supaya carian kedai tidak memadankan perkataan dalam teks ini.

## v0.11.80: pautan "How digital downloads work" dibuang dari hero (LIVE 30 Dis 2026 MYT)

Pemilik: "buang je lah how digital download works tu". Hero kini satu butang sahaja. Penerangan digital kekal di `/faq/#digital`.

## v0.11.79: tajuk hero general (LIVE 30 Dis 2026 MYT)

Pemilik mahu "ayat general": tajuk = "Motivational wall art for every room" (dahulu "... for the room you work in"); huraian Google halaman depan (inc/seo.php) ikut sama.

## v0.11.78: hero telefon lebih lapang (LIVE 30 Dis 2026 1:16 AM MYT)

Pemilik: "mcm pelik. dan juga check links tu" (hero telefon). Bawah 600 px: gambar 3:2, jarak tajuk ke butang 20 px (dahulu 10). Pautan hero di tengah bawah butang sehingga 1023 px. "How digital downloads work" kini ke `/faq/#digital` (dahulu `/shop/?show=digital`, senarai produk). Pada 390x664 butang mesti tamat sebelum y 609 (jalur cookie); kini 596.

## v0.11.77: borang Contact lebih ketat (LIVE 30 Dis 2026 1:08 AM MYT)

Pemilik 29 Dis 10:08 PM MYT minta Contact diketatkan selepas emel "Hi is anyone available to response now?". Emel itu tiada subjek, jadi BUKAN dari borang (borang sentiasa beri subjek "[Wallmotto] Contact form: ..."); ia dihantar terus ke hello@.

- Alamat emel dibuang dari halaman Contact, kaki laman dan jalur percaya; kekal di Privacy, Terms, Returns, About, emel pesanan. Atribut borang guna base64 (`data-f11-m`), dan REST halaman tidak lagi memberi alamat kepada pelawat (`f11_sc_email()`).
- Borang: mesej salam sahaja diminta tulis soalan (`f11_contact_vague()`); tawaran servis tetap sampai dengan tanda "[Possible sales pitch]" (`f11_contact_pitch()`); had 3 mesej sejam (dahulu 5).
- Blok Email halaman 183 dibuang melalui REST (sandaran: kedai-web/contact-29dis/). Baki: alamat masih ada dalam REST halaman track-order (`f11_track_form()`), tutup dalam versi seterusnya.

## v0.11.74: bilik dijana komputer dinyatakan di laman (28 Dis 2026)

Pemilik "3 ya" 28 Dis 7:26 PM MYT (thread Elak ban Google dan Pinterest). Nota bawah galeri setiap produk, FAQ, huraian schema dan llms.txt kini menyatakan gambar bilik dijana komputer; perkataan "photos" tidak lagi dipakai untuk mockup. FAQ (187) dan Size guide (188) diubah melalui REST. Jika foto bilik sebenar dipakai kelak, ayat ini mesti ditukar.

## v0.11.73: pos $0 untuk fail digital dalam schema (28 Dis 2026)

Pemilik "ya" 28 Dis 3:00 PM MYT (thread Naikkan Wallmotto di carian Google; dashboard A69).

- **Schema (`inc/google.php`):** variasi `digital-download` kini ada `shippingDetails`: kos 0.00 dan tempoh 0 hari (`handlingTime` dan `transitTime` 0) untuk negara yang sama dengan variasi cetakan (`f11_google_ship_countries()`, kini satu sumber untuk kedua-duanya). Sebab: Search Console memberi amaran pilihan "Missing field shippingDetails" pada Offer digital. Mesti kekal sama dengan halaman produk ("Instant download right after payment", "Nothing is shipped").
- **Suis undur tanpa pasang tema:** tetapan REST `f11_schema_pos_digital` = false.
- **Diuji:** laman ujian tempatan (2 produk: hanya variasi digital berubah, 5 variasi cetakan tidak berubah; suis mati dan hidup), kemudian 18 produk di laman sebenar.
- **Belum disahkan:** amaran itu hilang hanya selepas Google membaca semula halaman; semak dalam laporan Isnin. Panduan schema Google tidak menyebut fail digital secara khusus (carian 28 Dis); nilai 0 ialah cara rasmi menyatakan pos percuma.

## v0.11.81: satu folder gambar bagi setiap seed (30 Dis 2026)

Pemilik 30 Dis 4:08 PM MYT: "gambar mockup semua utk setiap satu seed, satu folder ya. jangan campur campur".

- `inc/folder-seed.php`: `POST wp/v2/media?f11_seed=SD045A` menyimpan gambar (asal + semua saiz kecil) dalam `wp-content/uploads/seed/SD045A/`. Kod yang tidak sah ditolak (400); tanpa parameter, muat naik kekal ikut tahun / bulan.
- `produk/tambah_produk.py media` memakainya sendiri dan berhenti jika gambar mendarat di folder lain. Gambar 18 produk lama tidak dipindahkan (URL gambar kekal untuk Google).
- Diuji di laman ujian tempatan: folder, 8 saiz kecil, tanda AI, kod tidak sah, tanpa log masuk, muat naik biasa.

## v0.11.83: poster saiz yang dipilih sahaja (LIVE 31 Dis 2026 2:30 PM MYT, pemilik "ya pasang")

Pemilik 31 Dis: selepas pembeli pilih saiz, tunjuk poster saiz itu sahaja dengan bentuk sebenar, supaya tiada aduan "saiz tak sama".
- `inc/saiz.php`: kedai membuat 4 gambar WebP (tinggi 1200 px, ~100 hingga 200 KB sekali) daripada fail induk digital, disimpan dalam `uploads/f11-saiz/<slug>/`, meta `_f11_saiz`. Tiada muat naik dan tiada media baharu. 8x10 dan 16x20 berkongsi 4:5.
- Dijana sendiri: sejurus produk diterbitkan, dan semakan harian (paling banyak 20 produk sehari, selang 1 minit) untuk yang belum ada atau yang induknya ditukar. Terus: `POST f11/v1/saiz/<slug>`; status: `GET f11/v1/saiz`. Satu produk pada satu masa (~6 s, ~140 MB dalam ujian tempatan).
- `product.js` `sizeView()`: carta lima saiz diganti poster besar + garis ukuran + poster ikut skala di atas sofa; design rata dalam galeri dan zumnya ikut saiz. Ketik saiz yang sama sekali lagi, atau "Compare all five sizes", melepaskan pilihan dan carta lima saiz keluar semula (pemilik 31 Dis 1:59 PM; ujian Chrome `uji/saiz-penuh.js`, enjin Safari `uji/saiz-safari.py`). Produk tanpa gambar ini kekal seperti dahulu.
- Mengisi juga carta lima saiz bagi produk yang tiada 5 gambar kecil `-poster-size-` (10 daripada 18 produk live pada 31 Dis tiada langsung pratonton).
- 18 produk live dijana dan dibanding dengan gambar cetak Printify (10 fail setiap produk): susunan sama, warna kertas beza paling tinggi 2 daripada 255.

## Peraturan Google untuk produk baharu (WAJIB, 30 Dis 2026)

Pemilik 30 Dis 8:07 AM MYT: "jadi peraturan google ini wajib difollow utk next product yang akan dipost nanti". Laman dan 18 produk sedia ada tidak diubah; tiada versi tema baharu.

1. **Bentuk bergilir.** Setiap produk baharu dalam `produk/teks.json` menyatakan `bentuk`; bentuk yang sama tidak boleh dipakai oleh dua produk baharu berikutnya.

| Bentuk | Isi | Bahagian | Perkataan | Tempat gantung | Hadiah |
|---|---|---|---|---|---|
| A | satu saat yang dikenali, kemudian tempat gantung | 2 | 110-160 | boleh | tidak |
| B | satu perenggan pendek | 1 | 60-90 | tidak | tidak |
| C | mula dengan apa yang nampak pada design dan sebabnya | 2 | 90-140 | tidak | tidak |
| D | tiga bahagian pendek | 3 | 130-200 | boleh | boleh |
| E | untuk siapa poster ini dihadiahkan | 1-2 | 80-150 | tidak | boleh |
| F | baca ayat poster itu baris demi baris | 1-2 | 120-200 | tidak | tidak |

2. **Fakta poster itu sahaja.** `fakta` = frasa (6 perkataan atau lebih) yang disalin daripada teks itu, tentang warna, huruf atau susunan. Buka gambar design dahulu. Skrip menyemak frasa itu wujud, menyebut perkara yang nampak dan tidak ada dalam teks lain; skrip TIDAK boleh mengesahkan ia benar, jadi Claude mesti banding dengan gambar.
3. **Semakan automatik.** `teks.py semak` menolak teks, pembuka, tajuk atau fakta yang mengulang produk lain, dan ayat iklan lapuk. `tambah_produk.py` menjalankannya pada langkah `woo` dan `terbit`.
4. **Ulasan dan gambar pembeli** hanya yang sebenar.

Contoh format:

```json
"slug-baharu": {"bentuk": "B", "fakta": "one word on black, set off to one side", "blok": [["Tajuk", "Perenggan yang mengandungi fakta itu."]]}
```

Semua angka di atas anggaran Claude, bukan angka Google. 18 produk pertama (`LAMA` dalam `teks.py`) kekal ikut peraturan lama; bila satu ditulis semula dalam format baharu, peraturan baharu terpakai. Ujian: `python3 produk/uji_teks.py`. Susun atur 1, 2 dan 3 bahagian diuji pada halaman live (390 dan 1280 px, dalam pelayar sahaja): tiada limpahan; pada desktop, bahagian ganjil meninggalkan ruang kosong di kanan.

## Tukar design produk LIVE (31 Dis 2026, Courage)

Skrip: `gudang/produk/SD018A/_skrip/courage/ganti_live.py` (ID, SKU, harga, slug dan alamat muat turun kekal; media lama tidak dipadam). Selain galeri, design yang sama juga muncul di:

- 5 gambar kecil saiz `<slug>-poster-size-<saiz>-N.webp`. `f11_size_images()` membiarkan fail bertarikh PALING LAMA menang, jadi gambar baharu diberi tarikh media awal (1 Dis 2026).
- Butang Save (meta `f11_pin_image`) dan giliran plugin pin.
- Laman utama: tema mencari `home-sizes-courage-definition.`; fail terbaru menang. Nama `...definition.m1293-poster-framed-v4-3.webp` juga membuat tema menanda gambar AI sendiri.
- Fail induk digital: selepas `naik_induk.py naik`, DELETE lalu POST `f11/v1/digital/<slug>` supaya JPG lama tidak dihantar.
- `f11_size_images()` membaca 10 fail sahaja: selepas set gambar kecil saiz baharu dimuat naik, padam set lama yang diganti supaya jumlah kekal 10. Skrip gabungan untuk dua produk: `gudang/produk/SD018A/_skrip/v5/live/live.py`.

Nama gambar bilik mesti `-poster-framed-vN-N.webp`; nama lain (cth. `v3b`) tidak ditanda AI.

## QC SAMA: design = mockup = fail cetak (pemilik 31 Dis 2026)

Pemilik: "Patut ada QC yang check benda ni, sama tak design dengan mockup". Susunan baris yang pembeli nampak dalam gambar design mesti sama dalam setiap mockup, setiap saiz cetakan dan setiap fail digital. Jangan pecahkan baris semula ikut nisbah; besarkan atau kecilkan blok yang sama dan biar ruang kosong berbeza.

- Jalankan selepas mockup dan fail induk disimpan di gudang, sebelum langkah `woo`: `python3 /mnt/project-files/qc/skrip/sama_susunan.py SDnnn` (atau `--id SDnnn-0001 ...`). Salinan: `qc/sama_susunan.py`.
- Keputusan ditulis ke `gudang/produk/SDnnn/_semakan/sama.json`. `tambah_produk.py terbit` menolak produk yang gagal atau belum disemak.
- Cara ukur (31 Dis 2026): setiap baris design dicari terus dalam gambar saiz lain, dan sebaliknya; skala setiap baris (had beza 5%) dan beza dakwat dalam petak kecil diukur, jadi satu kata pendek ("a", "is") yang berpindah baris pun ditangkap. Kata berpindah = beza petak >= 0.54, sama <= 0.21 (had 0.25 teks kecil, 0.5 huruf besar). Diuji pada 503 pasangan yang ditanda cara lama: 479 salah ditangkap, 24 lagi dilihat dengan mata dan memang sama. Cara lama terlepas 21 draf SD045A (teks kecil sehingga 22% lebih besar) dan 46 draf SD044A (perenggan dipecah lain pada 5x7 dan A).
- Cara betul untuk nisbah lain: potong blok teks daripada fail 2:3 penuh, kecilkan sekata dan letak pada kanvas baharu. Jangan susun teks semula.
- Dua sebab gagal: `baris` (kata berpindah baris) dan `saiz` (kata sama, tetapi saiz relatif antara baris berubah lebih 5%: "A besar, B kecil" mesti kekal). Mockup dibanding dengan fail nisbah biliknya: pada SD059B, 96 mockup betul = 1.00, 43 mockup silap paling tinggi 0.81, had 0.90.

## QC WARNA: warna + perkataan mockup = design (pemilik 31 Dis 2026)

Pemilik: "mockup kena follow design seed. warna, perkataan, susunan perkataan dan lain lain ... tak boleh tipu customer macam ni". Bayang dan cahaya bilik boleh mengubah kecerahan, tetapi warna kertas dan dakwat mesti kekal seperti design. Kertas putih tidak boleh jadi krem atau kebiruan, hitam tidak boleh jadi kelabu.

- Jalankan selepas QC SAMA, sebelum langkah `woo`: `python3 /mnt/project-files/qc/skrip/sama_warna.py SDnnn` (atau `--id SDnnn-0001 ...`). Salinan: `qc/sama_warna.py`. Keputusan: `gudang/produk/SDnnn/_semakan/warna.json`. `tambah_produk.py` langkah `woo` dan `terbit` menolak produk yang gagal atau belum disemak.
- Ia mengukur setiap mockup dan setiap fail (design rata, semua nisbah digital) terhadap fail induk 2:3. Tanda gagal: `kertas` (rona kertas di tempat terang), `teduh` (rona kertas di tempat teduh), `kebiruan` (kertas cerah lebih biru daripada design), `gelap` (kertas terlalu gelap), `tinta` (warna huruf), `kata` (huruf berubah, hilang atau berpindah).
- Had ditetapkan daripada ukuran, bukan anggaran: 70 mockup daripada 10 seed. Mockup yang betul: 0 daripada 70 gagal. Perkataan yang sengaja dirosakkan: 176 daripada 182 ditangkap; yang terlepas ialah huruf kaki yang sangat kecil dalam bilik jauh. Warna dakwat salah: 37 daripada 37. Beza warna kertas yang kecil (bawah 4 ΔE) dalam mockup tidak selalu ditangkap, sebab itu fail rata juga diukur.
- Teks yang dipecah lain antara nisbah juga ditangkap (31 Dis: 46 draf SD044A pada 5x7 dan A). Skrip bertindih, ekor huruf dan bunga di hadapan bingkai tidak dikira salah.
- Punca asal: alat tampal, bukan design atau fail cetak. Cara lama (sehingga 27 Dis) menjadikan kertas kebiruan; cara 28 Dis menjadikan kertas krem dan hitam kelabu. `mockup-ai/my-mockup/alat-tampal/` kini mengekalkan warna secara lalai (salinan: `qc/alat-tampal/`). Jangan guna `--adun-28dis` untuk produk.
- 54 fail sebenar di Printify (18 produk live) diukur 31 Dis: warna sama dengan gambar design.

## Kod produk dalam wp-admin (v0.11.87, 1 Jan 2027)
Pemilik "ya" 1 Jan 2027: kod kita (SEED-BARIS, cth `SD013A-0007`) pada setiap produk, untuk dilihat dan dicari dalam wp-admin sahaja. `inc/kod.php`: meta tersorok `_f11_kod`; dipapar di bawah nama dalam senarai produk dan di bawah tajuk halaman edit; kotak carian produk menerima `SD013A`, `SD013A-0007` dan `SD013A-0007-M1707`. Tidak dicetak di kedai, schema atau Store API. **Sejak 2 Jan 2027 (v0.11.88) SKU ialah kod kita sendiri:** induk `SD013A-0007`, cetak `SD013A-0007-PST-1824`, digital `SD013A-0007-DIG`, sama di kedua-dua pembekal Printify. Jangan tukar SKU di satu tempat sahaja: pesanan dipadankan melalui SKU ini.
- Produk baharu: `tambah_produk.py` langkah `woo` menulis kod daripada `did`, langkah `semak` menyemaknya.
- Produk lama / pembetulan: `python3 produk/kod.py semak` (1 permintaan) atau `isi` (3 permintaan untuk semua produk); ia membanding cap jari SKU dan status sebelum dan selepas.
- 9 produk contoh 28 Dis (`set-28dis.json`) tiada kod kerana ayatnya tiada dalam Excel seed; kod tidak direka.

## Fail digital tambahan 20% lebih murah (v0.11.89, LIVE 2 Jan 2027, pemilik "ya")
Barang pertama dalam troli harga penuh; setiap fail digital selepas itu $7.92 (20% daripada $9.90). Poster cetak tidak didiskaun. `inc/tambah.php` menukar harga pada baris troli (`woocommerce_before_calculate_totals`), bukan kupon, jadi kupon kekal tutup dan tiada kotak kod. Bila poster dibuang, fail digital pertama kembali ke $9.90. Peratus: `F11_TAMBAH_PCT`; ayat dalam laci "Added to your cart": `f11_tambah_note()` (harga $9.90 ditulis di situ, ubah jika harga digital berubah). Troli digital sahaja: cadangan digital dahulu; troli dengan poster: cadangan poster kedua dahulu. Undur: pasang semula zip v0.11.88. Ujian Safari: `/mnt/project-files/kedai-web/diskaun-digital-2jan/`.

## Baris harga di bawah tajuk dibuang (v0.11.90, LIVE 2 Jan 2027, pemilik "ya")
Baris "Digital $9.90 / Printed poster from $27.90" mengulang harga dalam dua kotak format. Jangan pulangkan. Harga selepas pilihan: Digital = kotak format + bar beli; poster = butang saiz + "Total with shipping" + bar beli. Undur: pasang semula zip v0.11.89.
