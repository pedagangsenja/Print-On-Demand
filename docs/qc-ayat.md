# PQA v1.1: Proses QC Ayat (WAJIB untuk setiap seed)

**Didaftar:** 30 Dis 2026. **Keputusan pengguna (30 Dis 2026, waktu Malaysia):**
- 2:17 PM: "MUST ALWAYS CHECK KESESUAIAN DENGAN OVERALL FEEL OF THE SEED DESIGN ... ini peraturan wajib."
- 2:43 PM: "penyemak kedua maksudnya QC ke dua di chat baru dan juga QC ketiga di chat baru dalam satu thread. Jadikan ini QC wajib ... QC kena betul betul buat kerja."
- 2:59 PM: "anda sahkan feel seed itu perlu ya."
- 3:29 PM: "QC kita ini perlu register proses proses ini dan setiap seed perlu lalu proses ini ... Wajib lalu."
- 3:39 PM (v1.1): "satu lagi QC perlu tambah, adakah orang akan beli ayat ayat ini dan gantung di bilik atau rumah mereka?"

**Skop:** setiap seed, tanpa kecuali, sebelum satu design pun dibuat daripada senarai ayatnya. Dua thread setiap seed: `SDnnn Excel` (proses ini) kemudian `SDnnn Design` (hanya selepas P9).

**Satu arahan menentukan lulus atau tidak:** `python3 /mnt/project-files/gudang/skrip/qc_ayat.py daftar <SEED>`
Ia menyemak pintu P0-P9, merekod hasil dalam `gudang/daftar/qc-ayat-seed.json`, dan mencetak `BOLEH DESIGN: YA / TIDAK`.
**Thread design WAJIB jalankan arahan ini dahulu. TIDAK = jangan buat design.** Hanya ID daripada `qc_ayat.py siap <SEED>` boleh jadi design.

## Pintu

| Kod | Pintu | Siapa | Lulus bila | Bukti |
|---|---|---|---|---|
| P0 | Had gaya seed | Penulis | seed ada dalam `skrip/gaya_ayat.json` (had muat design) | gaya_ayat.json |
| P1 | Takrif feel ditulis | Penulis | buka design seed; tulis feel: ringkas, dari_design, padan, tidak | feel.<SEED> |
| P2 | Feel disahkan pengguna | **pengguna** | pengguna jawab takrif feel SEBELUM ayat ditulis; kata dia dicatat | feel.<SEED>.disahkan_azim |
| P3 | Ayat perangkap | Penulis | >= 5 ayat yang JELAS tidak padan feel, Status buang, disenarai dalam feel.<SEED>.perangkap | Excel + gaya_ayat.json |
| P4 | QC1 | Penulis + skrip | A1 bentuk, A2 ejaan, A3 tanda baca, A4 muat design, A5 pendua, A6 frasa dilindungi, A7 bukan arahan, A8 baris terbesar; mata pada pratonton; feel pada ayat besar + label + italik; trademark USPTO | Excel lajur QC, daftar/ayat-mata.json, ayat-tm.json |
| P5 | QC2 | Agen chat baharu, model lain daripada penulis | nampak hanya helaian design + paket.txt; tangkap SEMUA perangkap; setiap ayat PADAN | daftar/ayat-qc23.json, qc23-bukti/<SEED>/qc2-*.json |
| P6 | QC3 | Agen chat baharu lain | baca sebagai pembeli sasaran, orang 1 saat di Pinterest, dan pencari poster berlawanan feel; tangkap SEMUA perangkap; setiap ayat PADAN; senarai sama makna | ayat-qc23.json, qc23-bukti/<SEED>/qc3-*.json |
| P7 | QC4 beli + gantung | 1-2 agen chat baharu | setiap ayat ada skor 1-5, bilik gantung, pembeli, sebab; paket dicampur ayat Etsy yang terbukti laris / lemah dan ketepatan penyemak (AUC) direkod. **Merekod keutamaan A / B / C, bukan lulus / gagal** (lihat bawah) | Excel lajur M-N, ayat-qc23.json qc4, qc23-bukti/<SEED>/qc4-*.json |
| P8 | Semua ayat aktif LULUS | Skrip | tiada ayat aktif yang GAGAL / RAGU / TUNGGU | qc_ayat.py semak --tulis |
| P9 | Diluluskan pengguna | **pengguna** | pengguna kata lulus; `qc_ayat.py lulus <SEED> "<kata pengguna, tarikh, masa>"` tukar Status kepada lulus | qc-ayat-seed.json lulus_azim |
| P10 | Ujian pasaran (selepas terbit) | Thread design / produk + Analitik | kelompok pertama = keutamaan A dahulu; ukur setiap design (simpan Pinterest, klik, tambah troli, jualan) 30 hari; tulis lebih banyak seperti yang menang, hentikan yang kalah | laporan Analitik (belum dibina) |

## QC4: apa yang ia boleh dan tidak boleh jawab

Soalan pengguna: "adakah orang akan beli ayat ini dan gantung di bilik atau rumah mereka?"
**Ujian 30 Dis 2026 (bukti sendiri, sampel kecil):** dua pembaca baharu (Opus 5.6, Fable 5.2) menilai 113 ayat = 75 ayat SD045A + 18 ayat Etsy yang terbukti laris + 20 yang terbukti lemah (riset pencetus-beli: ulasan pembeli 161 kedai, banding dalam kedai sama; tema bukan lucu / bukan agama). Mereka tidak tahu yang mana satu. Ketepatan membezakan laris daripada lemah: **AUC 0.51 dan 0.48 (0.5 = teka)**. Contoh: "YOU CAN DO HARD THINGS" (lemah, x0.66) diberi 5 / 5; "FOR WHAT IT'S WORTH" (laris, x2.77) diberi 1 / 1.
**Kesimpulan:** membaca ayat TIDAK dapat meramal jualan, jadi QC4 tidak dipakai untuk meluluskan atau membuang ayat. Ia dipakai untuk: (1) bilik gantung setiap ayat (untuk mockup); (2) keutamaan: A = dua-dua penyemak beri purata >= 3.5; C = dua-dua <= 2 atau tiada bilik (DITAHAN daripada kelompok pertama, tidak dibuang); B = selebihnya; (3) sebab bertulis (cth "THIS" tidak jelas di dinding, terlalu peribadi untuk tetamu).
Skrip mengukur AUC setiap kali; jika suatu hari >= 0.70, QC4 boleh dinaikkan menjadi pintu lulus / gagal (versi baharu + keputusan pengguna).
**Perlindungan sebenar terhadap "design yang orang tak beli":** (a) peraturan berasas data dalam QC1 (pernyataan bukan arahan x0.50; menenangkan x1.39; optimis x1.31; bukan klise / lirik); (b) P10 ujian pasaran.

## Peraturan tetap

1. Ayat ditanda oleh MANA-MANA penyemak (TIDAK atau RAGU): betulkan sekali dalam baris yang sama dan semak semula, atau keluarkan (Status buang + sebab dalam Nota). Ditanda kali kedua = keluar.
2. Selepas sebarang pembetulan: pusingan pengesahan SEMUA ayat yang tinggal oleh QC2 + QC3 baharu (dengan perangkap).
3. Penyemak yang meluluskan mana-mana perangkap = semakan tidak sah; jalankan agen baharu. Jangan beritahu agen tentang perangkap, bilangan yang dijangka salah, atau keputusan penulis.
4. Teks ayat berubah = semua rekod semakannya tidak sah (mata, QC2, QC3).
5. Penulis tidak boleh memintas, mengubah rekod dengan tangan, atau melonggarkan skrip untuk meluluskan ayat. Perubahan pada proses = versi baharu (PQA v1.1 ...) dengan keputusan pengguna.
6. Baris tidak dipadam; ayat bagus yang tidak padan disimpan (Status buang) untuk seed yang feelnya padan (ID baharu + lajur Asal, dan mesti lalu proses seed itu).
7. Varian warna (cth SD045B-SD045H) = seed sendiri: feel sendiri, proses sendiri.

## Cara (ringkas)

`gudang/excel/README.md` (cara isi Excel + 3 bahagian akhir) · templat arahan agen `gudang/skrip/qc23-arahan/README.md` · `qc_ayat.py semak | tm | paket | catat | paket-beli | catat-beli | siap | daftar | lulus | uji`.

## Belum diliputi proses ini (diketahui)

Semua penyemak ialah AI · tiada QC yang boleh menjamin ayat laku (QC4 diukur: tidak dapat meramal) · trademark USPTO sahaja dan ayat besar sahaja (bukan EU / UK, label, italik) · tiada carian sama ada ayat sudah dijual penjual lain · QC menyemak betul atau salah, bukan laku atau tidak.

## Rekod seed

| Seed | Tarikh | Ditulis | Lulus QC1 | Lulus QC2 + QC3 | Selepas pengesahan | QC4 keutamaan | P9 |
|---|---|---|---|---|---|---|---|
| SD045A | 30 Dis 2026 | 180 | 109 | 83 | 75 | A 16, B 38, C 21 (AUC 0.51 / 0.48) | menunggu pengguna |
