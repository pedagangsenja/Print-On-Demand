"""Langkah 5b penuh (v1.9: SK02 v1.2 sisi diutamakan bila kad set tepi_utama): [SK14 tirus, SK16 lengkung baris pertama, jika kad ada rujukan] -> ukur -> SK01 condong -> SK02 ruang tepi -> SK03 kedudukan -> SK04 hitam putih bersih -> ukur semula.
Standard Lettering v1.2. Versi 1, 26 Nov 2026. v1.2 (27 Nov 2026, Belajar SK, ubahan had_ikut_skala): had bintik ukur ikut
skala matriks (luas x had asal), supaya hiasan kecil (sinar K9) tidak masuk / keluar kotak selepas SK02 dan SK03 tidak tersasar.

Turutan tetap. Setiap pembetulan hanya jalan bila ukurannya tersasar melebihi had (asas.HAD) dan kad ada angka
rujukannya. Tiga pembetulan pertama digabung menjadi SATU matriks dan imej asal dilukis semula sekali sahaja
(kurang kabur). Imej asal tidak ditimpa. Imej yang gagal pintu G1-G3 tidak patut dihantar ke sini.
Semakan akhir: tiada dakwat menyentuh tepi kanvas; ukuran dalam had. Jika gagal: lulus=False -> jana semula.
Ejaan MESTI disemak semula pada imej hasil (standard 5b).

Guna: python3 betulkan.py <kad> <folder keluar> <imej> [<imej> ...] [--condong D] [--tepi P]
Hasil: <folder keluar>/<nama imej> + <folder keluar>/log_5b.jsonl (ukuran sebelum, tindakan, ukuran selepas).
"""
import json
import sys
from pathlib import Path

import numpy as np

import asas
import SK01_condong
import SK02_ruang_tepi
import SK03_kedudukan
import SK04_hitam_putih
import SK16_lengkung
import SK14_tirus
import SK18_garis_luar

VERSI = "5b v1.11 (23 Dis 2026)"  # v1.11: SK18 garis luar pelekat dibuang dahulu (kad yang melarang outline). v1.10: gabungan cawangan: SK01 v1.3 (sudut rujukan "tidak pasti" tidak diputar; dahulu "v1.7" sesi ecstatic-mayer) + SK16 lengkung baris pertama (dahulu SK16, "v1.7" sesi serene-carson) + SK14 tirus baris pertama (v1.8) + SK02 v1.2 tepi_utama (v1.9). v1.4 hab (ukur_semula + had_ikut_skala) + SK01 v1.1: kad tiada condong dengan sudut rujukan terukur diluruskan
MIN = 0.0005  # had bintik SK05 (bahagian kanvas) pada imej asal


def betulkan(rgb, ruj, had=asas.HAD):
    # v1.7 (1 Dis 2026, keputusan pengguna): SK16 melenturkan baris pertama dahulu, bila kad ada rujukan lengkung.
    # v1.8 (1 Dis 2026): SK14 tirus baris pertama dahulu (sebelum lenturan), bila kad ada rujukan tirus.
    t13 = t14 = t18 = None
    # v1.11 (23 Dis 2026): SK18 dahulu, supaya ukuran condong / ruang tepi / kedudukan dibuat pada huruf, bukan garis luar.
    if ruj.get("tiada_garis_luar"):
        rgb, t18 = SK18_garis_luar.buang(rgb)
    if ruj.get("tirus_baris1_pct") is not None:
        rgb, t14 = SK14_tirus.tirus(rgb, ruj["tirus_baris1_pct"])
    if ruj.get("lengkung_baris1_pct") is not None:
        rgb, t13 = SK16_lengkung.lentur(rgb, ruj["lengkung_baris1_pct"])
    sebelum, M, tindakan, semasa = asas.ukur(rgb), np.eye(3), {}, rgb
    if t18:
        tindakan["SK18"] = t18
    if t14:
        tindakan["SK14"] = t14
    if t13:
        tindakan["SK16"] = t13
    luas = 1.0  # v1.2 (ubahan had_ikut_skala): had bintik ikut skala, supaya hiasan kecil tidak masuk / keluar kotak
    for sk in (SK01_condong, SK02_ruang_tepi, SK03_kedudukan):
        m, cat = sk.matriks(asas.ukur(semasa, MIN * luas), ruj, had)
        tindakan[sk.ID] = cat
        if m is not None:
            M = m @ M
            luas = abs(np.linalg.det(M[:2, :2]))
            semasa = asas.lukis(rgb, M, halus=False)
            # 5b v1.2 (28 Nov 2026, Belajar SK: BAIKI SK01): ukur semula selepas putar dan betulkan baki, paling banyak
            # 2 kali lagi. Ukuran pertama boleh tersasar (K7M s123 15.5 di had julat; klein3 K9B s123 12.1 -> 13.4).
            for _ in range(2 if sk is SK01_condong else 0):
                m2, c2 = sk.matriks(asas.ukur(semasa), ruj, had)
                if m2 is None:
                    break
                M = m2 @ M
                semasa = asas.lukis(rgb, M, halus=False)
                cat.setdefault("ulang_putar", []).append(c2["putar_darjah"])
    ubah = any(t["jalan"] for t in tindakan.values())
    hasil = asas.lukis(rgb, M) if ubah else rgb
    hasil, tindakan["SK04"] = SK04_hitam_putih.betul(hasil, ruj, had, selepas_ubah=ubah)
    selepas = asas.ukur(hasil, MIN * luas)
    # v1.2: SK02 diukur semula selepas SK04 (hiasan halus yang dibersihkan SK04 mengecilkan kotak blok) dan
    # dijalankan sekali lagi pada imej asal dengan matriks gabungan, jika ruang tepi masih di luar had.
    m2, cat2 = SK02_ruang_tepi.matriks(selepas, ruj, had)
    if m2 is not None and selepas["kotak"]:
        M = m2 @ M
        hasil, tindakan["SK04"] = SK04_hitam_putih.betul(asas.lukis(rgb, M), ruj, had, selepas_ubah=True)
        selepas, tindakan["SK02_ulang"] = asas.ukur(hasil, MIN * luas), cat2
    gagal = []
    if selepas["sentuh_tepi"]:
        gagal.append("dakwat menyentuh tepi kanvas (huruf mungkin terpotong)")
    if abs(SK02_ruang_tepi.beza_tepi(selepas, ruj)[0]) > had["tepi"]:
        gagal.append(f"ruang tepi masih di luar had: beza {SK02_ruang_tepi.beza_tepi(selepas, ruj)[0]} mata")
    if ruj["condong_darjah"] is not None and not SK01_condong.tidak_pasti(ruj):
        sasaran, h = ((ruj["condong_darjah"], had["condong"]) if (ruj["kad_condong"] or ruj.get("jenis_condong") == "ricih (skew)")
                      else (0.0, SK01_condong.HAD_LURUS))
        if abs(selepas["condong_darjah"] - sasaran) > h:
            gagal.append(f"condong {selepas['condong_darjah']} masih di luar had (sasaran {sasaran})")
    return hasil, dict(versi=VERSI, rujukan=ruj, had=had, sebelum=sebelum, tindakan=tindakan, selepas=selepas,
                       lulus=not gagal, gagal=gagal)


if __name__ == "__main__":
    a = sys.argv[1:]
    pil = {}
    while len(a) >= 2 and a[-2].startswith("--"):
        pil[a[-2][2:]] = a[-1]
        a = a[:-2]
    if len(a) < 3:
        sys.exit(__doc__)
    kid, keluar, ruj = a[0], Path(a[1]), asas.rujukan(a[0], pil.get("condong"), pil.get("tepi"))
    for f in a[2:]:
        hasil, log = betulkan(asas.muat(f), ruj)
        asas.simpan(hasil, keluar / Path(f).name)
        with open(keluar / "log_5b.jsonl", "a") as fh:
            fh.write(json.dumps(dict(imej=f, kad=kid, **log), ensure_ascii=False) + "\n")
        t = {k: (v.get("putar_darjah") or v.get("skala") or v.get("alih_px") or "jalan") for k, v in log["tindakan"].items() if v["jalan"]}
        print(Path(f).name, "| tindakan:", t or "tiada", "| condong", log["sebelum"]["condong_darjah"], "->",
              log["selepas"]["condong_darjah"], "| tepi sisi", min(log["sebelum"]["tepi"]["kiri"], log["sebelum"]["tepi"]["kanan"]), "->",
              min(log["selepas"]["tepi"]["kiri"], log["selepas"]["tepi"]["kanan"]), "atas/bawah",
              min(log["sebelum"]["tepi"]["atas"], log["sebelum"]["tepi"]["bawah"]), "->",
              min(log["selepas"]["tepi"]["atas"], log["selepas"]["tepi"]["bawah"]),
              "| lulus" if log["lulus"] else f"| GAGAL: {log['gagal']}")
