# Enjin Resipi (Jabatan 2 Design / section Resipi)

Dibina 7 Dis 2026. Satu enjin untuk semua poster font sebenar: **peraturan gaya tetap (resipi) + ayat (design) → poster dalam 5 nisbah**.

## Dua jenis fail

| Fail | Isi | Siapa ubah |
|---|---|---|
| `gaya/<ID>.json` (RESIPI) | Peraturan tetap satu gaya: font setiap peranan, huruf besar/kecil, saiz, tebal, senget, distress, jarak huruf / kata / baris, jidar, jajaran, susunan slot, had setiap slot, peraturan memilih perkataan | Hanya bila gaya diubah (versi naik) |
| `contoh/<ID>.json` (DESIGN) | Ayat sahaja, diletak ke dalam slot resipi | Setiap design baharu |

Tukar ayat, gaya kekal. Design tidak boleh mengubah font, saiz atau jarak.

## Prinsip

1. Peraturan diikat pada **tempat** (slot / peranan), bukan pada perkataan.
2. Enjin **tidak meneka**: nilai yang tiada dalam resipi = `RALAT RESIPI`.
3. Ayat di luar had slot = `DITOLAK` untuk resipi itu. Enjin tidak mengubah gaya supaya muat.
4. Semua ukuran ialah nisbah. Unit asas = tinggi huruf besar peranan `unit`, sebagai % lebar poster.
5. Jika satu nisbah wajib ditolak, seluruh design ditolak (tiada fail ditulis).

## Guna

```
python3 resipi.py semak   contoh/OM01.json
python3 resipi.py jana    contoh/OM01.json --keluar <folder>      # 5 fail JPG + <ID>.rekod.json
python3 resipi.py helaian contoh/OM01.json contoh/OM03.json --keluar banding.jpg
```

Kod keluar: 0 lulus · 1 semakan GAGAL · 2 DITOLAK (ayat langgar had) · 3 RALAT RESIPI.

## Hasil

| Nisbah | Piksel (300 DPI) | Saiz diwakili |
|---|---|---|
| 2:3 | 7200 x 10800 | 24x36 in |
| 3:4 | 5400 x 7200 | 18x24 in |
| 4:5 | 4800 x 6000 | 16x20 in, 8x10 in |
| 11:14 | 3300 x 4200 | 11x14 in |
| A | 7016 x 9933 | A1 (digital) |

JPG kualiti 95, profil sRGB dibenam, tanda 300 DPI. Nama fail `<ID>_<nisbah>_<LxT>.jpg`. Tiada bleed (nilai Printify belum disahkan).

`<ID>.rekod.json` = rekod "style" design itu untuk senarai design lulus: resipi + versi + cap resipi, ayat setiap slot, dan bagi setiap nisbah: font, saiz (px dan pt), tebal, saiz blok, jidar, semakan.

## Medan resipi (semua wajib)

- `kanvas`: `latar`, `dakwat`, `pusat_y`, `had_lebar`, `had_tinggi`, `skala_muat_min` (1.0 = blok tidak boleh dikecilkan).
- `peranan.<nama>`: `font`, `huruf` (besar / kecil / asal), `susun` (`kata` = disusun kata demi kata dengan jarak tetap; `terus` = ditulis terus, untuk skrip), satu daripada `tinggi_caps_pctW` atau `saiz_unit`, `tebal` (pecahan saiz font; berat font dipilih melalui fail font), `senget_darjah`, `distress` (`null` atau `{kekuatan, butir_unit}`), `warna`.
  - `susun: kata` juga perlu `track_em`, `jarak_kata_capH`, `justify`, `lebar_maks_W`.
  - `susun: terus` juga perlu `had_lebar_W`, `kecil_min` (had pengecilan).
  - `jenis: garis` perlu `lebar_W`, `tebal_unit`, `warna`.
- `jarak["a>b"]`: `{pitch: n}` (atas ke atas) atau `{gap: n}` (bawah ke atas), dalam unit. Setiap pasangan yang berlaku mesti ada.
- `susunan`: senarai slot ikut turutan: `slot`, `peranan`, `baris_min`, `baris_maks`, pilihan `kata_maks`.
- `peraturan_kata`: peraturan memilih perkataan untuk setiap slot (untuk penulis ayat dan QC).
- `nisbah_wajib`; pilihan `nisbah.<nisbah>` = tindihan peraturan untuk satu nisbah.

## Ujian (7 Dis 2026)

- 10 design `OM01`–`OM10` (resipi `SC-OM-A` hingga `E`) dijana pada 4800x7200 dan dibanding piksel demi piksel dengan hasil enjin lama (`poster-skrip-caps-v2/skrip/enjin4.py`): beza 0 bagi kesemua 10. Enjin lama boleh diganti.
- Kesemua 10 muat dalam 5 nisbah tanpa dikecilkan.
- `UJI-CIRI` menguji latar gelap, garis, senget dan distress. Ia bukan gaya.
- `UJI02-tolak`, `UJI03-tolak` = contoh ayat yang ditolak.

## Versi 1.2 (8 Dis 2026)

Tambahan pilihan; resipi v1.1 menghasilkan piksel yang sama (165 render diuji: OM01-OM10, UJI, 20 resipi kombinasi KF-K01..K20, 5 nisbah setiap satu, beza 0).

- `campur` (peranan susun `terus`): teks `*...*` dalam satu baris memakai peranan lain, cth. `[soh-fuh] noun • *English*`. Warna boleh berbeza. (Menutup had "satu baris = satu peranan" untuk baris terus.)
- `jenis: "hiasan"`: satu glyph font simbol sebagai baris sendiri (sapuan) atau `hujung` slot (hati selepas kata terakhir).
- Slot: `geser_W` (susun berperingkat), `jarak_masuk` (jarak berbeza untuk baris pertama slot, cth. antara perkara bernombor), `hujung`.
- Jarak `{"dasar": x}` = garis dasar ke garis dasar (untuk skrip yang ekornya tidak sekata). Garis boleh `putar_darjah`.
- v1.3 (8 Dis): hiasan boleh ada `tebal` (pilihan). CT-E kini Callison (paling hampir baju contoh selepas 444 font diukur).
- v1.4 (8 Dis): slot boleh ada `jajar` sendiri (kiri / tengah / kanan) dalam blok; kanvas `kiri_x` (blok dijangkar kiri, rekod tambah `jidar_kanan_W`). Resipi CT-G..J tiru 4 contoh Etsy (caps sempit hitam, editorial krim, caps tebal + perenggan kanan, petikan caps sempit); font Winner Sans / Highrise (berbayar, tidak dikomit) + EB Garamond (OFL). Regresi v1.1: 165 render, beza 0.
- Kanvas `bawah_y` (ganti `pusat_y`): blok dijangkar pada bawah (gaya definisi: hujung blok tetap, ayat panjang naik ke atas).

Resipi `CT-A` hingga `CT-F` (gaya ikut 6 contoh pemilik, 8 Dis) + design `contoh/CT-*.json`; skrip pembina `skrip/bina_gaya_contoh.py` (ukuran ditentukur daripada gambar contoh). Semakan v2 (8 Dis): setiap resipi dijana dengan ayat SAMA seperti contoh dan ditindih pada gambar contoh; ukuran (saiz, jarak garis dasar, lebar) dilaras ikut ukuran itu. Font A-D ditukar 8 Dis (pemilik kata font lama buruk): Playfair Display Black/ExtraBold + EB Garamond, kedua-dua lesen OFL (percuma, boleh dijual dalam poster); fail font di folder projek `fonts/Serif/ofl/`, tidak dikomit. Belum diluluskan pemilik.

## Had versi 1.1

- Satu baris = satu peranan. Dua gaya dalam baris yang sama (cth. satu perkataan senget di tengah baris tegak) belum disokong.
- Tiada perenggan balut automatik (gaya definisi perlukannya).
- Distress = butiran rawak asas, bukan tekstur daripada fail.
- Jajaran: tengah atau kiri sahaja.

Resipi `SC-OM-*` ialah contoh ujian. **Tiada gaya pelancaran diluluskan pemilik setakat 7 Dis 2026.**

Font tidak disimpan dalam repo (berlesen). Laluan font relatif kepada `/mnt/project-files/fonts/` atau `POD_FONTS`. Gambar hasil tidak dikomit.

## Resipi BS-A / BS-B (9 Dis 2026)

Sans geometri huruf kecil tebal (Urbanist 700, OFL) di atas + slogan skrip berus kering condong (Better Rattler Rough, Design Bundles) di bawah, ikut rujukan pemilik. BS-A latar gelap, BS-B latar krim; ukuran sama. Ditentukur dengan tindih pada rujukan (`skrip/bs_iou_sans.py`: Urbanist 700 IoU 0.786, terbaik daripada 13 sans; `skrip/bs_kalib.py`: saiz skrip 1.208 unit, garis dasar kata ke skrip 2.199 unit). Design `contoh/BS01`-`BS10` (ayat asal). Font Urbanist di `fonts/Sans/ofl/urbanist/` (instance statik wght 700 daripada fail variable), tidak dikomit. Belum diluluskan pemilik.
