# Wallmotto: kedai demo penuh (WordPress Playground)

Buka pautan ini dalam Chrome, Edge atau Safari (komputer lebih baik):

https://playground.wordpress.net/?blueprint-url=https://raw.githubusercontent.com/pedagangsenja/Print-On-Demand/claude/project-thread-q0m4xj/kedai-wallmotto/blueprint.json

Kali pertama mengambil masa 1 hingga 2 minit (WordPress, WooCommerce 11.3.1, Kadence 1.6.0.2 dan tema Fable 11 dipasang dalam pelayar).

## Apa yang berfungsi
- Laman penuh: utama, kedai, 7 produk contoh, troli, checkout, halaman maklumat, carian, 404.
- Beli: pilih Digital atau Unframed print, Pay dengan "Test payment" (tiada wang bergerak), halaman terima kasih, muat turun fail contoh (JPG + ZIP, 1/10 saiz sebenar).
- Admin: anda sudah log masuk sebagai admin (bar hitam di atas). Pesanan di WooCommerce > Orders, produk di Products.

## Had
- WordPress berjalan DALAM pelayar anda (WebAssembly). Tiada pelayan, tiada orang lain boleh melihat.
- Muat semula atau tutup tab = semua data kembali asal (pesanan, perubahan admin hilang).
- Emel tidak dihantar. Stripe/PayPal belum disambung. Harga, pos dan tarikh sampai = nilai contoh.

## Fail
- `blueprint.json`: resipi pemasangan yang dibaca oleh Playground.
- `tema/kedai-fable11/`: tema anak Kadence (fon Jost + Instrument Sans, OFL; lesen di `assets/fonts/OFL.txt`).
- `persediaan/`: skrip PHP tetapan kedai + produk contoh, gambar contoh, fail digital contoh, `f11-test-tools.php` (DEMO SAHAJA, jangan pasang di laman sebenar).
- `dist/*.zip`: dibina oleh `bina.sh`. Selepas ubah `tema/` atau `persediaan/`, jalankan `./bina.sh` dan komit zip baharu.
