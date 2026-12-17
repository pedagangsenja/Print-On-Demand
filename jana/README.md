# Jana pukal (GitHub Actions)

Satu seed + senarai ayat → setiap ayat jadi satu design lengkap, dijalankan dalam runner GitHub (CPU percuma untuk repo awam), hasil terus ke storan Azim (Google Drive melalui rclone). Token Claude hanya untuk menulis ayat dan menyemak sampel.

## Setiap design (ID = `<seed>-<nombor ayat>`, cth. `SD040-001`)
- `cetak/` 5 fail cetak Printify (bp 282/450: inci × 300 + 9 px bleed), JPG q95, sRGB, 300 DPI. QC C6–C12 (`qc/semak_fail_cetak.py`) setiap fail.
- `digital/<ID>-digital.zip`: 24x36, 18x24, 16x20, 11x14 in + A1 (tanpa bleed) + README.
- `web/`: design rata 2000×3000 (zum), imej "Available sizes" (`qc/imej_saiz_flat.py`, log sha256 fail cetak), 6 mockup (templat seed).
- `produk.json`: tajuk, huraian, tag, alt, SKU (`<ID>-PST-0810` … `<ID>-DIG`), harga K5.
- `_laporan/`: laporan JSON, `produk-*.csv`, helaian kecil (QC sampel Claude), `qc-hf-*.json` (OCR Florence-2: mockup RAGU + sampel 5% untuk mata), `qc-ayat.json` (MiniLM: pendua + hampir petikan terkenal).

## Cara jalan
1. Claude tulis ayat dalam `jana/seed/<seed>/ayat.json` (senarai `{judul, utama, senarai}`); ayat di luar had resipi DITOLAK (bukan dipaksa).
2. Claude push fail permintaan `jana/minta/<nama>.json` (contoh: `minta-contoh/SD040-uji.json`) → workflow `Jana pukal seed` mula sendiri. Atau butang Run workflow (bila fail ini ada di cawangan lalai).
3. Serentak 2 lapis: ayat dibahagi rata kepada 20 job (had pelan Free; `serentak` dalam fail minta untuk Pro 40), setiap job guna 4 proses CPU. 100 ayat ≈ 7-10 minit, 1,000 ayat ≈ 30-35 minit (anggaran dari masa ujian tempatan). Beberapa fail minta (seed lain) boleh dipush serentak; job lebih 20 beratur.

## Rahsia (repo awam)
- Font berlesen + templat mockup berbayar TIDAK dalam repo. Ia dalam `aset-<seed>.tar.gpg` (AES256), dipecah < 7 MB di Drive `Wallmotto-jana/_aset/<seed>/`; runner sambung, semak sha256, nyahsulit, padam di hujung.
- Hasil tidak di-commit dan tidak dimuat naik sebagai artifact.
- Secrets: `DRIVE_TOKEN` (teks dari `rclone authorize "drive"`; atau `RCLONE_CONF` penuh, remote `drive`) dan `ASET_KUNCI` (kata laluan aset; salinan di project files `jana-pukal/ASET_KUNCI.txt`).

## Seed baharu
Tambah `jana/seed/<seed>/resipi.json` (+ enjin dalam `enjin/` jika gaya baharu) dan bina aset disulit dengan font + templat seed itu.
