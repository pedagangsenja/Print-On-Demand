# Fail digital dijana selepas bayaran (25 Dis 2026)

Kedai simpan fail induk sahaja (PNG tanpa kehilangan, ~2 hingga 7 MB setiap design). 7 JPG + ZIP dijana oleh tema (`inc/digital.php`) selepas pesanan dibayar, dan dipadam selepas 30 hari tidak diguna. Pautan pembeli kekal; klik seterusnya menjana semula.

Design baharu:
1. Render 7 nisbah (`enjin-7-nisbah.tgz` dalam project files), kemudian `induk.py <slug> <folder>` (tambah slug dalam `D` di `akhir.py` dahulu).
2. `naik_induk.py <folder> naik <slug>`.
3. `POST /wp-json/f11/v1/digital/<slug>` untuk uji jana, kemudian `GET /wp-json/f11/v1/digital` untuk alamat muat turun variasi.
4. Variasi sedia ada: `naik_induk.py <folder> pasang <slug>=<produk>/<variasi>`.

Design bertekstur (ambition-definition): PNG lebih besar daripada JPG, jadi induknya ialah JPG jualan (53 MB).
Salinan induk: `/mnt/project-files/digital-nilai/jana-lepas-bayar/induk-8-design.tar` (sandaran variasi dalam folder sama). Simpan induk sebagai tar SAHAJA: storan projek menambah metadata ~5.8 KB pada setiap PNG/JPG, jadi sha256 tidak lagi sepadan dengan rekod.json. Bekerja dalam `/tmp`, bukan terus dari storan projek.
