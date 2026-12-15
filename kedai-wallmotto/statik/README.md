# Versi statik kedai demo (artifact Claude)

Salinan HTML statik demo WordPress untuk pratonton pantas. Troli dan checkout = gambar sahaja.

1. Jalankan demo tempatan di http://127.0.0.1:9400 (lihat README folder induk).
2. `python3 -I rangkak.py` simpan semua halaman + aset ke /tmp/statik/out.
3. `node troli.js` ambil gambar troli/checkout (telefon + desktop; skrin setinggi halaman supaya butang Checkout melekat tidak menutup jumlah), kemudian `python3 -I potong.py telefon-troli=<px> ...` potong kaki laman (nombor dicetak oleh troli.js) dan simpan WEBP ke out/statik/. Sebelum langkah 4: salin `statik.css` + `statik.js` ke /tmp/statik/skrip/.
4. `python3 -I statik.py` kecilkan srcset (150/200/580/600/1024), sekat butang troli (statik.js), bina cart.html + checkout.html.
5. `python3 -I padat.py` nama fail pendek ke /tmp/w (327 fail pada v0.10.0). Jumlah troli contoh dalam kapsyen `statik.py` (kini $47.19) mesti sama dengan gambar troli.
6. Semak: `python3 -I layan.py 8801 /tmp/w`, `node semak_halaman_statik.js http://127.0.0.1:8801 <out>`, `node uji.js`.
7. Terbit: salin /tmp/w ke /home/user/w, publish_files (had 256 fail satu panggilan: dua kali).
