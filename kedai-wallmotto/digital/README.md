# Fail digital dijana selepas bayaran (25 Dis 2026)

Kedai simpan fail induk sahaja (PNG tanpa kehilangan, ~2 hingga 7 MB setiap design). 7 JPG + ZIP dijana oleh tema (`inc/digital.php`) selepas pesanan dibayar, dan dipadam selepas 30 hari tidak diguna. Pautan pembeli kekal; klik seterusnya menjana semula.

Design baharu:
1. Render 7 nisbah (`enjin-7-nisbah.tgz` dalam project files), kemudian `induk.py <slug> <folder>` (tambah slug dalam `D` di `akhir.py` dahulu).
2. `naik_induk.py <folder> naik <slug>`.
3. `POST /wp-json/f11/v1/digital/<slug>` untuk uji jana, kemudian `GET /wp-json/f11/v1/digital` untuk alamat muat turun variasi.
4. Variasi sedia ada: `naik_induk.py <folder> pasang <slug>=<produk>/<variasi>`.

**Beban pelayan (31 Dis 2026, Hostinger menyekat laman):** satu thread sahaja memuat naik ke kedai pada satu masa (dijaga sendiri oleh `kedai-wallmotto/giliran.py` dalam `naik_induk.py`, `tambah_produk.py`, `printify_bina.py`; skrip kedua menunggu, tuntutan thread terhenti luput selepas 5 minit; papar giliran: `python3 kedai-wallmotto/giliran.py`; skrip kedai baharu mesti panggil `giliran.ambil()` sebelum setiap permintaan), satu permintaan pada satu masa (jeda `JEDA_KEDAI`, lalai 1.5 s). Semak satu design dengan `GET f11/v1/digital?slug=<slug>` (sha256 penuh); tanpa `slug` = senarai ringan semua design. Jika keluar "Bot Verification", berhenti sekurang-kurangnya 30 minit; jangan pintas.

Design bertekstur (ambition-definition): PNG lebih besar daripada JPG, jadi induknya ialah JPG jualan (53 MB).
Salinan induk: `/mnt/project-files/digital-nilai/jana-lepas-bayar/induk-8-design.tar` (sandaran variasi dalam folder sama). Simpan induk sebagai tar SAHAJA: storan projek menambah metadata ~5.8 KB pada setiap PNG/JPG, jadi sha256 tidak lagi sepadan dengan rekod.json. Bekerja dalam `/tmp`, bukan terus dari storan projek.
