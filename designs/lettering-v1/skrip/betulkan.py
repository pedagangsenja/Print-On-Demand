"""Langkah 5b penuh: ukur -> SK01 condong -> SK02 ruang tepi -> SK03 kedudukan -> SK04 hitam putih bersih -> ukur semula.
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

VERSI = "5b v1.6 (29 Nov 2026)"  # v1.6 semakan italik (amaran sahaja)  # v1.5 Belajar SK BAIKI SK01 ukur_akhir;   # v1.3 focused-allen (SK01 ukur_semula sleepy-edison + SK02 ukur_semula_selepas_SK04) + had_ikut_skala lucid-galileo
MIN = 0.0005  # had bintik SK05 (bahagian kanvas) pada imej asal


def betulkan(rgb, ruj, had=asas.HAD):
    sebelum, M, tindakan, semasa = asas.ukur(rgb), np.eye(3), {}, rgb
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
    # 5b v1.5 (29 Nov 2026, Belajar SK: BAIKI SK01, ubahan ukur_akhir): jika condong AKHIR (selepas SK02 + SK04) masih di
    # luar had, SK01 dijalankan sekali lagi pada ukuran akhir itu (matriks gabungan, dilukis semula sekali) dan hasil
    # yang lebih dekat dengan sudut kad disimpan. Sebab: ukuran dalam gelung SK01 (imej kasar) lain daripada ukuran akhir
    # (zturbo K22c s123: 0.0 lawan 1.9; klein3 K9B s123: 13.4 lawan 15.5).
    if ruj["kad_condong"] and ruj["condong_darjah"] is not None:
        beza = abs(selepas["condong_darjah"] - ruj["condong_darjah"])
        m3, c3 = SK01_condong.matriks(selepas, ruj, had)
        if beza > had["condong"] and m3 is not None:
            M3 = m3 @ M
            h3, t3 = SK04_hitam_putih.betul(asas.lukis(rgb, M3), ruj, had, selepas_ubah=True)
            s3 = asas.ukur(h3, MIN * luas)
            if abs(s3["condong_darjah"] - ruj["condong_darjah"]) < beza and not s3["sentuh_tepi"]:
                hasil, selepas, M, tindakan["SK04"] = h3, s3, M3, t3
                tindakan["SK01_akhir"] = c3
    gagal = []
    if selepas["sentuh_tepi"]:
        gagal.append("dakwat menyentuh tepi kanvas (huruf mungkin terpotong)")
    if abs(SK02_ruang_tepi.beza_tepi(selepas, ruj)[0]) > had["tepi"]:
        gagal.append(f"ruang tepi masih di luar had: beza {SK02_ruang_tepi.beza_tepi(selepas, ruj)[0]} mata")
    if ruj["kad_condong"] and ruj["condong_darjah"] is not None and \
            abs(selepas["condong_darjah"] - ruj["condong_darjah"]) > had["condong"]:
        gagal.append(f"condong {selepas['condong_darjah']} masih di luar had (rujukan {ruj['condong_darjah']})")
    # v1.6 (29 Nov 2026): SEMAK italik huruf (skew) lawan kad. Amaran sahaja, tidak menggagalkan dan tidak dibetulkan
    # (ricih merosakkan bentuk huruf); punca ialah prompt, jadi amaran ini masuk QC langkah 5 (kelas 'italik', belajar.py).
    amaran = []
    if ruj.get("italik_darjah") is not None and selepas.get("italik_darjah") is not None and \
            abs(selepas["italik_darjah"] - ruj["italik_darjah"]) > had.get("italik", 8.0):
        amaran.append(f"italik huruf {selepas['italik_darjah']} lain daripada kad (rujukan {ruj['italik_darjah']})")
    return hasil, dict(versi=VERSI, rujukan=ruj, had=had, sebelum=sebelum, tindakan=tindakan, selepas=selepas,
                       lulus=not gagal, gagal=gagal, amaran=amaran)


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
              "| italik", log["selepas"].get("italik_darjah"), "| lulus" if log["lulus"] else f"| GAGAL: {log['gagal']}",
              f"| AMARAN: {log['amaran']}" if log["amaran"] else "")
