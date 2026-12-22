"""SK11 Frasa daripada decode (Standard Lettering v1.2, langkah 1c dan 5 QC B). Versi 1.1, 30 Nov 2026.
v1.1: condong huruf utama untuk rujukan ricih memakai 'condong_asal_darjah' SK09 v1.5 (kata bukan skrip sahaja).
v1.2: kata dalam bekas (label) daripada mata 'bekas_peranan'; hiasan sisi daripada mata 'blok_mata.sisi' (sedia ada).
v1.3 (1 Dis 2026, IMG_5846): 'lengkung_baris' (baris pertama / akhir melengkung; ikut bulatan = lencana, bentuk 'a round badge');
      huruf yang diputar ikut bulatan tidak lagi diberi frasa condong.

Masalah yang dibaiki (audit 28 Nov): angka decode hampir tidak sampai ke prompt. Frasa Kad Gaya ditulis dengan mata,
jadi boleh bercanggah dengan ukuran. Contoh K24: rekod decode menunjuk tepi strok licin (4%), tetapi frasa mata ialah
"brush script", dan 6 imej pertama bertepi kasar.

Skrip ini ialah SATU jadual tetap (JADUAL) yang menukar ukuran kepada "tong" dan setiap tong kepada SATU frasa prompt:
  ciri(rekod)      -> senarai ciri terukur: medan, nilai, tong (BM), frasa (Inggeris), teras atau tidak
  draf_kad(rekod)  -> draf isi Kad Gaya (bentuk kad.BLOK) daripada ciri + medan mata; setiap medan bertanda sumbernya
Dipakai dua kali, dengan jadual yang SAMA:
  1. langkah 1c: gambar upload -> draf kad (frasa daripada angka; mata hanya menambah yang skrip tidak boleh ukur:
     jenis huruf (skrip / sans / serif), teks, hiasan);
  2. langkah 5 QC B: imej jana -> ciri yang sama; ciri LULUS jika imej jatuh dalam tong yang sama dengan upload,
     iaitu "imej ini akan dihuraikan dengan frasa yang sama". SK10 melaporkan ciri teras lulus n / m.
Sempadan tong diletak daripada ukuran 16 gambar rujukan (decode/IMG_*.json, 28 Nov 2026) dan pertimbangan Claude;
belum diuji dengan jana baharu. Jalur (toleransi di sempadan) mengelak lulus / gagal bertukar kerana beza kecil.
Peraturan "angka mengatasi mata": kata "brush" hanya dipakai bila tepi strok diukur kasar.
Had: jenis huruf, hiasan dan teks kekal daripada mata. Ruang tepi tidak diambil daripada upload (kebanyakan upload
dipotong rapat); ia keputusan cetak dalam kad. Tekstur tidak dijana dalam v1.2 (Cetak v1).

Guna: python3 SK11_frasa.py decode/IMG_5840.json [...]         -> decode/kad/<nama>.json + ringkasan
      python3 SK11_frasa.py decode/IMG_5840.json --lawan K24     -> banding frasa draf dengan kad tulisan tangan
"""
import json
import sys
from pathlib import Path

import numpy as np

VERSI = "SK11 v1.4 (jadual F1)"  # v1.4 (2 Dis 2026, gabung cawangan): dua v1.3 selari digabung: (a) laughing-einstein lengkung_baris / lencana LN; (b) gracious-darwin resipi tekstur (SK13) ke kad; huruf font = bukan hand-lettered; sempit = condensed
HERE = Path(__file__).resolve().parent

# ciri: (sempadan tong, label BM, frasa Inggeris, jalur toleransi di sempadan, teras)
JADUAL = {
    "tepi_strok": dict(unit="% tepi kasar", sempadan=[8, 16], jalur=2.0, teras=True,
                       tong=["licin", "sedikit kasar", "kasar / bertekstur"],
                       frasa=["smooth clean edges", "slightly rough hand-drawn edges", "rough textured edges"]),
    "condong_huruf_utama": dict(unit="darjah", sempadan=[5, 15, 28], jalur=3.0, teras=True,
                                tong=["tegak", "condong sedikit", "condong", "sangat condong"],
                                frasa=["upright", "slightly slanted to the right", "leaning to the right",
                                       "strongly slanted to the right"]),
    "condong_huruf_sokongan": dict(unit="darjah", sempadan=[5, 15, 28], jalur=3.0, teras=False,
                                   tong=["tegak", "condong sedikit", "condong", "sangat condong"],
                                   frasa=["upright", "slightly slanted to the right", "leaning to the right",
                                          "strongly slanted to the right"]),
    "condong_blok": dict(unit="darjah", sempadan=[3, 10], jalur=1.5, teras=True,
                         tong=["mendatar", "naik sedikit ke kanan", "naik jelas ke kanan"],
                         frasa=[None, "tilts slightly so each line rises toward the right",
                                "rises clearly toward the right"]),
    "tebal_utama_kata": dict(unit="indeks tebal", sempadan=[0.21, 0.29], jalur=0.02, teras=False,
                             tong=["ringan", "tebal", "sangat tebal"], frasa=["light", "bold", "very heavy"]),
    "tebal_utama_baris": dict(unit="% tinggi baris", sempadan=[10, 18], jalur=1.5, teras=False,
                              tong=["ringan", "tebal", "sangat tebal"], frasa=["light", "bold", "very heavy"]),
    "kontras_strok": dict(unit="nisbah tebal / nipis", sempadan=[1.7, 3.0], jalur=0.2, teras=False,
                          tong=["sekata", "kontras sederhana", "kontras tinggi"],
                          frasa=["an even stroke width", "moderate thick-and-thin contrast",
                                 "high thick-and-thin contrast"]),
    "hubungan_baris": dict(unit="% sela", sempadan=[0.3, 1.5], jalur=0.2, teras=False,
                           tong=["bertindih sedikit", "rapat", "terpisah"],
                           frasa=["sit close together and overlap slightly", "sit close together",
                                  "are clearly separated"]),
    "saiz_sokongan": dict(unit="nisbah tinggi sokongan / utama", sempadan=[0.6, 0.85, 1.15], jalur=0.05, teras=False,
                          tong=["jauh lebih kecil", "lebih kecil", "sama besar", "lebih tinggi"],
                          frasa=["medium", "large", "very large", "very large and taller than the main lines"]),
    "saiz_penyambung": dict(unit="nisbah tinggi penyambung / utama", sempadan=[0.5, 0.85], jalur=0.05, teras=False,
                            tong=["kecil", "lebih kecil", "sama besar"], frasa=["small", "smaller", "very large"]),
}
KATEGORI = {  # ciri kategori: nilai -> frasa; lulus = nilai sama
    "bekas": dict(teras=True, frasa={"pejal": "a small solid rectangular label", "garis luar": "a thin outlined box",
                                     "tiada": None}),
    "garis_sapuan": dict(teras=False, frasa={"ada": "a long swash or short dash strokes", "tiada": None}),
    "penjajaran": dict(teras=True, frasa={"rata kiri": "left-aligned", "tengah": "centered", "rata kanan": "right-aligned",
                                          "sama lebar (kiri dan kanan rata)": "every line stretched to the same width"}),
    "jenis_condong": dict(teras=True, frasa={
        "ricih (skew)": "rises toward the right along slanted baselines while every vertical stroke stays upright, like sheared lettering, not rotated",
        "putar (tilt)": None, "tiada": None, "tidak pasti (semua huruf condong)": None,
        "tidak pasti": None}),
    "bentuk_blok": dict(teras=False, frasa={"segi empat": "one tight block", "bujur / membulat":
                                            "one tight block with a rounded outline", "tidak sekata": "one loose block"}),
}
# jenis huruf: daripada medan mata 'kelas' (BM, kata kunci) -> kata nama Inggeris. Angka boleh mengubahnya (lihat _nama).
JENIS = [("monoline", "monoline script lettering"), ("skrip", "script lettering"), ("serif", "serif letters"),
         ("sans", "sans-serif letters"), ("marker", "marker lettering"), ("potong", "cut-paper block letters"),
         ("gemuk", "chunky rounded block letters"), ("blok", "block letters"), ("lukisan tangan", "hand-drawn letters")]


def cap(t):
    return t[:1].upper() + t[1:]


def _wajaran(senarai, kunci):
    v = [(x.get(kunci), x.get("tinggi_px") or 1) for x in senarai if x.get(kunci) is not None]
    return float(np.average([a for a, _ in v], weights=[b for _, b in v])) if v else None


def _tong(nama, nilai):
    j = JADUAL[nama]
    i = int(np.searchsorted(j["sempadan"], abs(nilai) if nama.startswith("condong") else nilai, side="right"))
    return i, j["tong"][i], j["frasa"][i]


def ciri(r):
    """Ciri terukur satu rekod decode. Pulang {nama: dict(nilai, tong, frasa, teras, asas)}."""
    s, g, B = r["susunan"], r.get("seluruh") or {}, r["baris"]
    K = [k for k in r.get("kata") or [] if k.get("tinggi_px") and not k.get("auto_baris")]   # auto_baris: SK09 v1.6
    U = [k for k in K if k.get("peranan") == "utama"]
    S = [k for k in K if k.get("peranan") == "sokongan"]
    P = [k for k in K if k.get("peranan") == "penyambung"]
    bu = [b for b in B if b["peranan_saiz"] == "utama"]
    lurus = s.get("jenis_susunan", "baris lurus") == "baris lurus"
    asas_u = ("kata utama", U) if U else ("baris utama", bu) if (lurus and bu) else ("seluruh blok", None)
    c = {}

    def tambah(nama, nilai, asas, jadual=None):
        if nilai is None:
            return
        i, t, f = _tong(jadual or nama, nilai)
        j = JADUAL[jadual or nama]
        if nama.startswith("condong") and nilai < -j["sempadan"][0] and f:
            f = f.replace("right", "left")
        c[nama] = dict(nilai=round(float(nilai), 3), tong=t, indeks_tong=i, frasa=f, teras=j["teras"], asas=asas,
                       jadual=jadual or nama)

    ambil = lambda kunci, kg=None: (_wajaran(asas_u[1], kunci) if asas_u[1] else g.get(kg or kunci))
    # ricih (skew): condong huruf dilapor dalam bingkai gambar ASAL (tolak sudut garis dasar), kerana ukuran dibuat
    # selepas blok diluruskan dan strok yang sebenarnya tegak akan terbaca condong.
    ricih = s.get("jenis_condong") == "ricih (skew)"
    tolak = s["condong_darjah"] if ricih else 0.0
    _c = lambda v: None if v is None else v - tolak
    tambah("tepi_strok", ambil("tepi_kasar_pct"), asas_u[0])
    # v1.1 (30 Nov 2026): bila ricih dan kata utama ada 'condong_asal_darjah' (SK09 v1.5, diukur terus pada gambar asal),
    # pakai nilai itu; cara lama (tolak sudut) mewarisi ralat putaran NEAREST (IMG_5775: -4.9, sebenarnya kira-kira 0).
    ua = [k for k in U if k.get("condong_asal_darjah") is not None]
    if ricih and ua:
        tambah("condong_huruf_utama", _wajaran(ua, "condong_asal_darjah"), asas_u[0])
    else:
        tambah("condong_huruf_utama", _c(ambil("condong_huruf_darjah")), asas_u[0])
    if S:
        tambah("condong_huruf_sokongan", _c(_wajaran(S, "condong_huruf_darjah")), "kata sokongan")
    tambah("condong_blok", s["condong_darjah"], "blok")
    if U:
        tambah("tebal_utama", _wajaran(U, "indeks_tebal"), "kata utama", "tebal_utama_kata")
    elif lurus and bu:
        tambah("tebal_utama", _wajaran(bu, "tebal_strok_pct"), "baris utama", "tebal_utama_baris")
    elif g.get("indeks_tebal") is not None:
        tambah("tebal_utama", g["indeks_tebal"], "seluruh blok", "tebal_utama_kata")
    if c.get("tepi_strok", {}).get("indeks_tong", 2) < 2:              # tekstur merosakkan ukuran kontras
        tambah("kontras_strok", ambil("kontras_strok"), asas_u[0])
    if s.get("sela_baris_pct"):
        tambah("hubungan_baris", float(np.median(s["sela_baris_pct"])), "blok")
    tu = _wajaran(U, "tinggi_px")
    if tu and S:
        tambah("saiz_sokongan", _wajaran(S, "tinggi_px") / tu, "kata")
    if tu and P:
        tambah("saiz_penyambung", _wajaran(P, "tinggi_px") / tu, "kata")
    kat = dict(
        bekas=("pejal" if any(b.get("bekas") == "pejal" for b in B) else
               "garis luar" if any(b.get("bekas") == "garis luar" for b in B) else "tiada"),
        garis_sapuan="ada" if any(e["jenis"].startswith("garis") for e in r["elemen"]) else "tiada",
        bentuk_blok=g.get("bentuk_blok"), jenis_condong=s.get("jenis_condong") if abs(s["condong_darjah"]) >= 3 else None)
    if lurus:
        kat["penjajaran"] = s["penjajaran"]
    for n, v in kat.items():
        if v is not None:
            c[n] = dict(nilai=v, tong=v, frasa=KATEGORI[n]["frasa"].get(v), teras=KATEGORI[n]["teras"], asas="blok", jadual=n)
    return c


def banding_ciri(ruj, jana):
    """QC B ikut ciri: lulus = tong sama (atau nilai dalam jalur sempadan tong rujukan)."""
    a, b = ciri(ruj), ciri(jana)
    keluar = []
    for n, x in a.items():
        y = b.get(n)
        if y is None or x.get("jadual") != y.get("jadual"):
            continue
        # Ujian 384 imej (banding/ciri_ujian.json, 28 Nov 2026):
        #  - tepi kasar pada rujukan biasanya TEKSTUR (grunge, kapur, bayang) yang v1.2 sengaja tidak jana (Cetak v1),
        #    jadi tepi_strok hanya dibanding bila rujukan licin atau sedikit kasar;
        #  - saiz_penyambung tidak membezakan (lulus 38% dengan rujukan sendiri, 45% dengan rujukan lain): maklumat.
        if n == "tepi_strok" and x["indeks_tong"] == 2 and not (ruj.get("mata") or {}).get("tepi_kasar_dijana"):
            keluar.append(dict(ciri=n, teras=False, kira=False, rujukan=x["nilai"], tong_rujukan=x["tong"], frasa_rujukan=x["frasa"],
                               jana=y["nilai"], tong_jana=y["tong"], lulus=None, hampir=False,
                               catatan="tidak dibanding: tekstur rujukan ditambah oleh skrip (Cetak v1), bukan dijana"))
            continue
        kira = n != "saiz_penyambung"
        if n in KATEGORI:
            lulus, hampir = x["nilai"] == y["nilai"], False
        else:
            j = JADUAL[x["jadual"]]
            lulus = x["indeks_tong"] == y["indeks_tong"]
            hampir = False
            if not lulus and abs(x["indeks_tong"] - y["indeks_tong"]) == 1:
                sem = j["sempadan"][min(x["indeks_tong"], y["indeks_tong"])]
                v = abs(y["nilai"]) if n.startswith("condong") else y["nilai"]
                hampir = abs(v - sem) <= j["jalur"]                  # jatuh di tepi sempadan: dikira lulus (hampir)
        keluar.append(dict(ciri=n, teras=x["teras"] and kira, kira=kira, rujukan=x["nilai"], tong_rujukan=x["tong"],
                           frasa_rujukan=x["frasa"], jana=y["nilai"], tong_jana=y["tong"], lulus=bool(lulus or hampir),
                           hampir=bool(hampir)))
    return keluar


def _nama(kelas, tepi_idx):
    """Kata nama jenis huruf daripada medan mata; angka mengatasi mata bagi kata 'brush'."""
    k = (kelas or "").lower()
    nama = next((en for bm, en in JENIS if bm in k), "lettering")
    catatan = "mata"
    if ("sempit" in k or "condensed" in k) and "sans" in nama and "condensed" not in nama:   # v1.3 (1 Dis 2026, K57)
        nama, catatan = "condensed " + nama, "mata (sempit)"
    if "berus" in k and "skrip" in k:
        if tepi_idx >= 1:
            nama, catatan = "brush script lettering", "mata + angka (tepi kasar: 'brush' dibenarkan)"
        else:
            catatan = "mata + angka (tepi licin: kata 'brush' dibuang)"
    return nama, catatan


def _kes(teks):
    t = "".join(ch for ch in teks if ch.isalpha())
    if t.isupper():
        return "upper"
    if t.islower():
        return "lower"
    # v1.3 (1 Dis 2026, IMG_5846 'Making a'): kata kecil selepas kata pertama = huruf besar pada kata pertama SAHAJA
    # ('asal': teks ayat dipakai seperti ditulis). Dahulu 'title' -> 'Caring With'.
    kata = [w for w in teks.split() if any(ch.isalpha() for ch in w)]
    return "asal" if len(kata) > 1 and any(w[:1].islower() for w in kata[1:]) else "title"


def draf_kad(r):
    """Draf isi Kad Gaya (bentuk kad.BLOK) daripada rekod decode. Setiap medan ada sumbernya."""
    c, mata, s = ciri(r), r.get("mata") or {}, r["susunan"]
    K = [k for k in r.get("kata") or [] if k.get("tinggi_px") and not k.get("auto_baris")]   # auto_baris: SK09 v1.6
    sumber = {}
    f = lambda n: c.get(n, {}).get("frasa")
    ti = c.get("tepi_strok", {}).get("indeks_tong", 0)
    # v1.3: tekstur (SK13) dipasang oleh SK06 selepas jana. Tepi kasar upload datang daripada tekstur itu, jadi prompt
    # meminta tepi bersih (jika tidak, kasar berganda: prompt + SK06).
    rt = (r.get("tekstur") or {}).get("resipi")
    if rt and "tepi_strok" in c:
        c["tepi_strok"] = dict(c["tepi_strok"], frasa="clean solid edges", nota="tekstur SK06 (SK13): tepi kasar tidak diminta")
    huruf, kes = {}, {}
    for per, saiz_lalai, cond in (("utama", "very large", "condong_huruf_utama"),
                                  ("sokongan", f("saiz_sokongan") or "large", "condong_huruf_sokongan"),
                                  ("penyambung", f("saiz_penyambung") or "smaller", None)):
        kk = [k for k in K if k.get("peranan") == per]
        if not kk and per != "utama":
            continue
        km = mata.get("kelas_huruf")
        if isinstance(km, dict):                              # format lama: kelas setiap baris; ambil baris pertama
            km = next(iter(km.values()), None)
        kelas = (kk[0].get("kelas_mata") if kk else None) or km
        nama, cat = _nama(kelas if isinstance(kelas, str) else "", ti)
        # "connected" hanya untuk skrip: kata sans kecil beresolusi rendah boleh nampak bersambung pada skrip ukur
        bersambung = (all(k.get("bersambung") for k in kk) if kk else
                      (r.get("seluruh") or {}).get("kongsi_komponen_terbesar", 0) > 0.3)
        sambung = "connected " if ("script" in nama and bersambung) else ""
        tebal = f("tebal_utama") if per == "utama" else None
        if per != "utama" and kk:
            it = _wajaran(kk, "indeks_tebal")
            tebal = _tong("tebal_utama_kata", it)[2] if it is not None else None
        teks_semua = " ".join(mata.get("teks_rujukan") or [])
        kes[per] = (max((_kes(k["teks"]) for k in kk), key=["lower", "asal", "title", "upper"].index) if kk
                    else _kes(teks_semua) if teks_semua else "title")
        if kes[per] == "upper" and "letters" in nama:
            nama = nama.replace("letters", "capitals")
        slant = f(cond) if cond else None
        if per == "sokongan" and slant is None:
            slant = f("condong_huruf_utama")
        if kk and all((k.get("garis") or {}).get("ikut_bulatan") for k in kk):
            slant = None     # v1.3 (1 Dis 2026, IMG_5846): huruf diputar ikut bulatan, bukan condong ('slanted to the left' salah)
        lebih_tinggi = "taller than the main lines" in saiz_lalai
        saiz = saiz_lalai.replace(" and taller than the main lines", "")
        bahagian = [saiz, tebal, (sambung + nama).strip()]
        penuh = " ".join(x for x in bahagian if x) + " with " + (f("tepi_strok") or "clean edges")
        if lebih_tinggi:
            penuh += ", taller than the main lines"
        if slant and slant != "upright":
            penuh += ", " + slant
        if kes[per] == "title":
            penuh += ", with a big capital"
        huruf[per] = dict(penuh=penuh, ringkas=" ".join(x for x in [tebal, (sambung + nama).strip()] if x))
        sumber["huruf." + per] = ("angka: saiz, tebal, tepi, condong; jenis huruf: " + cat + "; huruf besar / kecil: teks (mata)")
    amaran = []
    for per in ("utama", "sokongan"):
        jenis = {_nama(k.get("kelas_mata") or "", ti)[0] for k in K if k.get("peranan") == per}
        if len(jenis) > 1:
            amaran.append("kata %s berlainan jenis huruf (%s): satu frasa tidak cukup; tetapkan peranan ikut jenis huruf"
                          % (per, ", ".join(sorted(jenis))))
    hier = ("All the lines are about the same size." if c.get("saiz_sokongan", {}).get("tong", "sama besar") in ("sama besar", "lebih tinggi")
            and c.get("saiz_penyambung", {}).get("tong", "sama besar") == "sama besar"
            else "The main words are larger than the small connecting words.")
    # v1.3: semua kata ber-kod huruf font (bukan tulisan tangan / skrip / berus) -> poster tipografi, bukan hand-lettered
    FONT = {"SP", "SPS", "SL", "SB", "sn", "SLB", "SRF", "VAR", "GMK", "WST", "GRL"}
    kod_h = {(k.get("resipi") or {}).get("huruf") for k in (mata.get("kata") or [])}
    font = bool(kod_h) and kod_h <= FONT
    blok = dict(
        medium="typographic quote poster" if font else "lettering quote poster", gaya="bold block-letter" if font else "hand-lettered", latar_warna="solid black", latar_isi=None,
        tepi=f("tepi_strok"), bentuk=f("bentuk_blok") or "one tight block",
        # Ricih (skew) TIDAK diminta dalam prompt: ujian 29 Nov 2026 (K26u pusingan 1) menunjukkan frasa ricih tidak
        # menghasilkan ricih (MOSS 2 darjah, ERNIE 4-7 darjah) dan 3 daripada 4 imej gagal mata (garis luar, tanda petikan).
        # Model menjana mendatar; skrip 5b (SK01 v1.2) yang membuat ricih mengikut sudut rujukan.
        condong=(None if s.get("jenis_condong") == "ricih (skew)" else f("condong_blok")),
        sentuh=f("hubungan_baris") or "sit close together", margin="wide empty black margins", huruf=huruf,
        tertinggi=None, hierarki=hier, hiasan=None, sisi=None, hiasan_kotak=[],
        tiada=["other colors", "outline", "shadow"], ada="solid white strokes on a clean black background",
        sama_lebar=c.get("penjajaran", {}).get("nilai") == "sama lebar (kiri dan kanan rata)",
        # ruang tepi TIDAK diambil daripada upload (kebanyakan upload dipotong rapat): 5b memakai ruang_tepi kad.
        rujukan=dict(condong_darjah=s["condong_darjah"], jenis_condong=s.get("jenis_condong"), tepi_upload_pct=s["tepi_min_pct"],
                     sumber=r["versi"] + " pada " + r["fail"]))
    # v1.3 (1 Dis 2026, IMG_5846): baris PERTAMA / AKHIR yang melengkung (garis_akhir: ukuran skrip atau putusan mata).
    # Frasa diletak pada baris itu sahaja oleh pembina (bahan). Teks ikut bulatan (SK09 v1.7 cara bulatan) = lencana.
    ikut_y = sorted(K, key=lambda k: k["kotak"][1])
    lb = {}
    for nama_, k in (("pertama", ikut_y[0] if ikut_y else None), ("akhir", ikut_y[-1] if len(ikut_y) > 1 else None)):
        gd = ((k or {}).get("garis_akhir") or {}).get("garis_dasar")
        bul = bool(((k or {}).get("garis") or {}).get("ikut_bulatan")) or \
            ((mata.get("resipi") or {}).get("susunan") == "LN" and gd in ("melengkung ke atas", "melengkung ke bawah"))
        if gd == "melengkung ke atas":
            lb[nama_] = ("bent into an arch along the top of an invisible circle, each letter tilted to follow the curve"
                         if bul else "arched gently upward")
        elif gd == "melengkung ke bawah":
            lb[nama_] = ("bent into a smile-shaped curve along the bottom of the same invisible circle, each letter tilted to "
                         "follow the curve" if bul else "curved gently downward")
    if lb:
        blok["lengkung_baris"] = lb
        sumber["lengkung_baris"] = "angka: SK09 garis setiap kata (cara bulatan / kuadratik) + putusan mata"
        if len(lb) == 2 and all("circle" in v for v in lb.values()):
            blok["bentuk"] = "a round badge"
            sumber["bentuk"] = "angka: baris pertama dan akhir ikut satu bulatan (lencana)"
    # hiasan untuk prompt: skrip hanya mengesan ada / tiada, jadi ayatnya datang daripada mata (medan 'blok_mata':
    # latar_isi, hiasan, hiasan_kotak, sisi, tertinggi). Ditanda sumber "mata".
    for kunci, nilai in (mata.get("blok_mata") or {}).items():
        if kunci in ("latar_isi", "hiasan", "hiasan_baki", "hiasan_kotak", "sisi", "tertinggi", "medium", "gaya"):
            blok[kunci] = nilai
            sumber[kunci] = "mata (blok_mata)"
    # v1.2 (30 Nov 2026): kata dalam bekas (label / kotak / reben) daripada mata, medan 'bekas_peranan':
    # {peranan: {bekas, nama, dalam}}. Dahulu label dikesan mata tetapi tidak sampai ke prompt (IMG_5775: label 'WHERE').
    for per, bk in (mata.get("bekas_peranan") or {}).items():
        if per in huruf and bk.get("bekas") and bk.get("nama") and bk.get("dalam"):
            huruf[per] = dict(bekas=bk["bekas"], nama=bk["nama"], dalam=bk["dalam"])
            sumber["huruf." + per] = "mata (bekas_peranan): kata dalam " + bk["nama"]
    for n, kunci in (("tepi", "tepi_strok"), ("bentuk", "bentuk_blok"), ("condong", "condong_blok"), ("sentuh", "hubungan_baris")):
        x = c.get(kunci)
        sumber[n] = ("angka: %s = %s -> %s" % (kunci, x["nilai"], x["tong"])) if x else "lalai (tiada ukuran)"
    sumber["hierarki"] = "angka: nisbah tinggi kata ikut peranan" if K else "lalai (tiada kotak kata)"
    sumber["medium, latar, margin, tiada, ada"] = "tetap v1.2 (hitam putih; ruang tepi ialah keputusan cetak dalam kad)"
    sumber["hiasan"] = "mata (senarai hiasan); skrip hanya mengesan ada / tiada"
    # kotak baris (piksel, kanvas 768 x 1024) daripada kotak kata
    if K:
        n_baris = max(1, len(mata.get("teks_rujukan") or K))
        tinggi_blok = (100 - s["tepi_pct"]["atas"] - s["tepi_pct"]["bawah"]) / 100 * 1024
        bul = lambda v: int(max(8, round(v / 8) * 8))
        uk = {}
        for per, nis in (("utama", 1.0), ("sokongan", c.get("saiz_sokongan", {}).get("nilai", 1.0)),
                         ("penyambung", c.get("saiz_penyambung", {}).get("nilai", 0.5))):
            kk = [k for k in K if k.get("peranan") == per]
            if kk:
                lebar = float(np.mean([(k["kotak"][2] - k["kotak"][0]) for k in kk])) / 100 * 768
                uk[per] = (bul(min(lebar, 624)), bul(tinggi_blok / n_baris * min(1.0, float(nis))))
        blok["ukuran"] = uk
        sumber["ukuran"] = "angka: kotak kata (mata menanda kotak, skrip mengukur) dan tinggi blok / bilangan baris"
    teras = [(n, x) for n, x in c.items() if x["teras"]]
    kad_min = dict(
        nama=mata.get("nama_gaya") or "Draf daripada decode " + r["fail"], ref=Path(r["fail"]).stem,
        versi="draf " + VERSI + " daripada rekod decode " + r["fail"], kelas="F1", dakwat=1, ruang_tepi=11, tekstur="tiada",
        julat="ikut bilangan baris rujukan", warna=dict(latar=("hitam", "#000000", "black"), dakwat=[("putih", "#ffffff", "white")]),
        medium="Bold typographic quote poster, portrait." if font else "Hand-lettered quote poster, portrait.",
        latar="Solid black background.",
        susunan="Lines stacked in %s; the lines %s." % (blok["bentuk"], blok["sentuh"]),
        huruf={per: (kes.get(per, "title"), h["penuh"], "white") if h.get("penuh") else
               (kes.get(per, "upper"), "%s inside a %s" % (h["dalam"], h["bekas"]), "black") for per, h in huruf.items()},
        # v1.2: hiasan kad = ayat Inggeris untuk prompt (rangka am memakainya), BUKAN senarai mata Bahasa Melayu: senarai
        # mata boleh memetik perkataan rujukan (IMG_5775: "label segi empat untuk 'WHERE'") dan perkataan itu bocor ke prompt.
        hierarki=hier, hiasan=blok.get("hiasan") or (("%s on each side of the %s line." % (cap(blok["sisi"]["frasa"]), next(
            (h["nama"] for h in huruf.values() if h.get("bekas")), "middle"))) if blok.get("sisi") else "No icons, no illustrations."),
        margin="Wide empty black margins.",
        larangan="White on black only, no outline, no shadow.", risiko=[], jangan_salin=mata.get("jangan_salin") or ["ayat asal"],
        qc=[("%s: %s" % (n.replace("_", " "), x["tong"]), True) for n, x in teras])
    sumber["gaya"] = ("kod huruf mata semua font (%s): poster tipografi" % ", ".join(sorted(kod_h))) if font else "lalai hand-lettered"
    if rt:                                                  # v1.3: resipi tekstur -> kad (SK06 membaca), bukan prompt
        kad_min["tekstur"] = rt["kad_teks"]
        kad_min["skrip_kemasan"] = ["SK06"]
        kad_min["resipi_tekstur"] = rt
        if rt.get("sk06"):
            blok["rujukan"]["tekstur"] = rt["sk06"]
        sumber["tekstur"] = "resipi tekstur: jenis %s (mata), kekuatan %s, tempat %s (SK13); dipasang SK06 selepas jana" % (
            "+".join(rt["kod"]), rt["kekuatan"], rt.get("pada"))
    for per in ("sokongan", "penyambung"):                 # pembina perlukan ketiga-tiga peranan
        if per not in huruf:
            tanpa = blok["huruf"]["utama"]["penuh"].replace(", with a big capital", "")
            blok["huruf"][per] = dict(penuh=tanpa, ringkas=blok["huruf"]["utama"]["ringkas"])
            kad_min["huruf"][per] = ("lower", tanpa, "white")
            sumber["huruf." + per] = "salinan utama (tiada kata peranan ini pada rujukan)"
    return dict(versi=VERSI, rekod=r["fail"], id=None, lulus=False, jenis_susunan=s.get("jenis_susunan"), amaran=amaran,
                kad=kad_min, blok=blok, sumber=sumber,
                ciri={n: {k: v for k, v in x.items() if k != "indeks_tong"} for n, x in c.items()},
                ciri_teras=[n for n, x in c.items() if x["teras"]],
                mata=dict(nama_gaya=mata.get("nama_gaya"), hiasan=mata.get("hiasan"), jangan_salin=mata.get("jangan_salin")),
                nota="Draf: frasa daripada angka decode (jadual F1). Semak hiasan dan jenis huruf dengan mata sebelum jadi kad.")


if __name__ == "__main__":
    a = sys.argv[1:]
    lawan = a[a.index("--lawan") + 1] if "--lawan" in a else None
    fail = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] != "--lawan")]
    if not fail:
        sys.exit(__doc__)
    for f in fail:
        r = json.loads(Path(f).read_text())
        d = draf_kad(r)
        keluar = Path(f).resolve().parent / "kad"
        keluar.mkdir(exist_ok=True)
        (keluar / (Path(f).stem + ".json")).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
        print("==", r["fail"], "|", d["jenis_susunan"])
        for per, h in d["blok"]["huruf"].items():
            print("  %-10s %s" % (per, h["penuh"]))
        print("  blok       tepi: %s | condong: %s | baris: %s | bentuk: %s" % (d["blok"]["tepi"], d["blok"]["condong"],
                                                                              d["blok"]["sentuh"], d["blok"]["bentuk"]))
        if lawan:
            sys.path.insert(0, str(HERE.parent))
            import kad
            b = kad.BLOK[lawan]
            print("  -- kad tulisan tangan", lawan)
            for per, h in b["huruf"].items():
                print("  %-10s %s" % (per, h.get("penuh") or h.get("dalam")))
            print("  blok       tepi: %s | condong: %s | baris: %s | bentuk: %s" % (b.get("tepi"), b.get("condong"), b.get("sentuh"), b.get("bentuk")))
