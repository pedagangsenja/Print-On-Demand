"""Enjin Design v1.3 (hitam putih): satu pintu masuk yang memakai decode dan QC baharu. Versi 1.5, 2 Dis 2026.
v1.5 (2 Dis 2026, gabung cawangan, keputusan pengguna): satu sekatan sahaja sebelum jana = SEKATAN di bawah
  (`sekatan`, `terima --sebab`, tiada pilihan paksa). v1.4 `--teruskan` (laughing-einstein) dibuang.
v1.3 (keputusan pengguna 30 Nov 2026): BORANG RESIPI dengan kamus gaya (kamus.py) dan semakan BOLEH TIRU sebelum jana.
  Aliran lain (prompt, jana, QC, skrip SK) sama seperti v1.2. Perintah baharu: `tiru`.
v1.1: 5b dijalankan semula bila kad / decode rujukan berubah.

Sebelum ini decode (SK09), frasa daripada angka (SK11), semakan ejaan (SK12) dan QC banding (SK10) ialah skrip
berasingan yang dijalankan dengan tangan. Fail ini menyambungkannya mengikut turutan Standard Lettering v1.2:

  0. python3 enjin.py borang <gambar upload>            (v1.6, 30 Nov 2026)
        gambar bernombor TANPA angka skrip (decode/borang/<nama>.jpg). Claude mengisi dalam decode/mata/<nama>.json,
        SEBELUM decode dijalankan: (a) borang garis setiap kata: mata = {arah, garis_dasar, condong, saiz, bekas};
        (b) BORANG RESIPI (v1.3), semua jawapan = kod kamus gaya (python3 kamus.py --borang):
            resipi = {susunan, hiasan [{kod, pada}], ikon [{kod, pada}], kesan [kod], warna};
            setiap kata: resipi = {huruf, bekas (jika ada), tambahan [kod rawatan, cth. IT]}.
  1b. python3 enjin.py tiru <nama gambar> [model ...]     (v1.3)
        semakan BOLEH TIRU: setiap item resipi -> teruji / anggaran / skrip 5b / belum / luar skop bagi setiap model.
        Dijalankan sendiri oleh `decode`; hasil di decode/tiru/<nama>.json dan di bawah gambar semakan.
  1. python3 enjin.py decode <gambar upload> [--id K26]
        decode gambar -> rekod (decode/<nama>.json) -> draf kad dengan frasa daripada angka (decode/kad/<nama>.json).
        Jika tiada fail mata, templat mata dibuat untuk diisi Claude (jenis huruf, teks, kotak kata, hiasan).
  2. python3 enjin.py lulus <nama gambar> --id K26
        selepas PENGGUNA meluluskan rekod decode dan draf kad: draf didaftar sebagai kad K26 (dimuat oleh kad.py).
  3. python3 enjin.py jana <K26><huruf ayat> <batch> [model ...]
        jana hitam putih (run_v12.sh), kemudian terus langkah 4.
  4. python3 enjin.py qc <batch> <K26><huruf ayat>
        bagi setiap imej: semakan ejaan automatik (menanda) -> pembetulan skrip 5b -> QC B (ciri lawan gambar upload)
        -> banding/<batch>_<kod>_qc.json + helaian gambar banding/<batch>_<kod>_helaian.jpg untuk semakan mata.
WARNA, LATAR CERAH DAN BAYANG (keputusan pengguna 1 Dis 2026: masuk v1.3; AI tetap jana hitam putih):
  python3 enjin.py warna <gambar>            SK17 ukur warna setiap peranan pada gambar upload (+ SK08 ukur bayang jika
        resipi ada BYG) -> resipi warna dalam kad. Dijalankan sendiri oleh `decode`.
  python3 enjin.py kemasan <batch> <Kxx><ayat>   selepas QC: SK07 warna -> SK08 bayang -> SK06 tekstur + saiz cetak.

SEKATAN SEBELUM JANA (sekatan v1.0, keputusan pengguna 1 Dis 2026). Sebab: pada K55r (lengkung), K57s (grunge) dan K58
(stensil) decode NAMPAK ciri itu, tetapi ia bertanda "belum" / "luar skop" dan jana tetap berjalan; pengguna yang jumpa.
Kini `jana` BERHENTI selagi ada halangan yang belum dijawab pengguna:
  a. python3 enjin.py zum <gambar>      potongan gambar dibesarkan (decode/zum/). Claude melihat SETIAP potongan, kemudian
        mengisi dalam mata/<gambar>.json: resipi.zum = {"tarikh": ..., "catatan": apa yang dilihat} dan
        resipi.tiada_kod = [ciri yang nampak tetapi TIADA kod kamus] ([] jika tiada).
  b. python3 enjin.py sekatan <Kxx> [model ...]     senarai halangan (juga dicetak oleh `lulus` dan `jana`).
  c. Claude BERTANYA pengguna bagi setiap halangan. Hanya selepas pengguna menjawab "terima tanpa ciri ini":
        python3 enjin.py terima <gambar> KOD[,KOD] --sebab "<jawapan pengguna>"     (decode/sekatan/<gambar>.json)
     Jika pengguna mahu ciri itu: bina laluan (frasa prompt atau skrip SK) dahulu. `terima` BUKAN untuk Claude putuskan.
Halangan = item resipi yang statusnya bukan teruji / anggaran / skrip bagi mana-mana model yang dijana; item laluan skrip
yang kadnya tiada rujukan skrip itu (lengkung, tirus, tekstur) atau di luar had skrip (lengkung / tirus bukan baris
pertama); ciri tiada_kod; gambar belum dizum. Kad lama tanpa rekod decode: sekatan tidak berkenaan.

Yang KEKAL dengan mata: QC A setiap imej (ejaan, teks rawak, cacat) dan kelulusan pengguna. Selepas mata merekod
keputusan dalam qc/<batch>.json, jalankan belajar.py (ia memaparkan calon ubahan QC B) dan belajar_sk.py.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "skrip"))
VERSI = "enjin v1.5"  # v1.5 (2 Dis 2026, gabung cawangan, keputusan pengguna): sekatan G (terima --sebab, tiada pilihan paksa) dipakai; sekat_tiru / --teruskan v1.4 (laughing-einstein) dibuang kerana _halangan sudah menahan status luar skop / belum / HILANG bagi semua kumpulan. e4 (1 Dis 2026): resipi warna (warna, kemasan). e3 (1 Dis 2026): sekatan sebelum jana (zum, sekatan, terima). e2 (1 Dis 2026): decode tekstur SK13 -> resipi tekstur kad -> SK06
MATA_TEMPLAT = dict(nama_gaya="", teks_rujukan=[], kelas_huruf="", susunan="", hiasan=[], jangan_salin=["ayat asal", "susun atur tepat"],
                    kata=[], _cara="Isi dengan mata: teks_rujukan = teks setiap baris; kata = [{teks, kotak [x0,y0,x1,y1] dalam % gambar, "
                                   "peranan utama / sokongan / penyambung, kelas (cth. skrip berus, sans pekat), "
                                   "mata {arah, garis_dasar, condong, saiz, bekas}}]. Borang 'mata' setiap kata diisi daripada gambar "
                                   "'enjin.py borang <gambar>' SEBELUM decode dijalankan.")


def _rujukan(kid):
    """Rekod decode gambar rujukan satu kad, atau None."""
    import kad
    ref = str(kad.KAD[kid].get("ref", ""))
    nama = (re.findall(r"IMG_\d+", ref) or [None])[0] if ref.startswith("IMG_") else None
    for cal in ([nama] if nama else []) + [Path(f).stem for f in os.listdir(HERE / "decode" / "kad")
                                         if json.loads((HERE / "decode" / "kad" / f).read_text()).get("id") == kid]:
        f = HERE / "decode" / (cal + ".json")
        if f.exists():
            return json.loads(f.read_text()), cal
    return None, nama


def _gambar_rujukan(nama):
    for d in ("upload", "rujukan"):
        for e in (".jpg", ".jpeg", ".png"):
            if (HERE / d / (nama + e)).exists():
                return HERE / d / (nama + e)
    return None


def cmd_decode(a):
    import SK09_decode as S9
    import SK11_frasa as S11
    kid = a[a.index("--id") + 1] if "--id" in a else None
    for g in [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] != "--id")]:
        nama = Path(g).stem
        mf = HERE / "decode" / "mata" / (nama + ".json")
        if not mf.exists():
            mf.parent.mkdir(parents=True, exist_ok=True)
            mf.write_text(json.dumps(MATA_TEMPLAT, ensure_ascii=False, indent=1) + "\n")
            print("  templat mata dibuat:", mf.relative_to(HERE), "(isi dengan mata, kemudian jalankan decode semula)")
        mt = json.loads(mf.read_text())
        teks = " ".join(mt.get("teks_rujukan") or []) or None
        # v1.3: borang resipi. Kod disahkan dengan kamus; medan yang dibaca SK11 diterbitkan daripada resipi HANYA bila
        # belum diisi tangan (kad yang sudah lulus tidak berubah).
        import kamus
        ralat_resipi = kamus.sahkan(mt)
        mt2, terbit = kamus.terbit_mata(mt) if mt.get("resipi") else (mt, [])
        r = S9.gabung_mata(S9.decode(g, HERE / "decode" / "semak" / (nama + ".jpg"), teks, mt2.get("kata") or None), HERE / "decode")
        if terbit:
            r["mata"] = dict(mt2, sumber="mata Claude", diterbitkan_daripada_resipi=terbit)
        # v1.4 (1 Dis 2026): decode TEKSTUR (SK13). Jenis = kod mata (kamus laluan "tekstur"); kekuatan + tempat = skrip.
        # Resipi tekstur masuk kad (SK11), BUKAN prompt; dipasang selepas jana oleh SK06.
        import SK13_tekstur as S13
        uk = S13.ukur(g, mt.get("kata"))
        rt, am_t = S13.resipi(uk, [x["kod"] if isinstance(x, dict) else x for x in (mt.get("resipi") or {}).get("kesan") or []],
                              kamus.entri)
        r["tekstur"] = dict(r.get("tekstur") or {}, ukuran=uk, resipi=rt, amaran=am_t)
        d = S11.draf_kad(r)
        tr = kamus.tiru(r, d) if mt.get("resipi") else None
        if tr:
            r["boleh_tiru"] = dict(versi=tr["versi"], ringkas=tr["ringkas"],
                                   tidak=[dict(kod=b["kod"], nama=b["nama"], pada=b["pada"], status=b["status"]) for b in tr["item"]
                                          if any(v not in ("teruji", "teruji (sedikit)", "skrip 5b", "skrip SK06") for v in b["status"].values())])
            (HERE / "decode" / "tiru").mkdir(exist_ok=True)
            (HERE / "decode" / "tiru" / (nama + ".json")).write_text(json.dumps(tr, ensure_ascii=False, indent=1) + "\n")
            _panel_tiru(HERE / "decode" / "semak" / (nama + ".jpg"), tr)
        r["resipi_ralat"] = ralat_resipi
        (HERE / "decode" / (nama + ".json")).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n")
        lama = HERE / "decode" / "kad" / (nama + ".json")
        if lama.exists():                                  # kekalkan id, kelulusan dan catatan yang sudah diberi
            l = json.loads(lama.read_text())
            d["id"], d["lulus"] = l.get("id"), l.get("lulus", False)
            if l.get("catatan"):
                d["catatan"] = l["catatan"]
        if kid:
            d["id"] = kid
        lama.parent.mkdir(exist_ok=True)
        lama.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
        print("== %s | %s | id %s | lulus %s" % (r["fail"], d["jenis_susunan"], d["id"], d["lulus"]))
        for am in r.get("amaran", []) + d["amaran"]:
            print("  amaran:", am)
        for per, h in d["blok"]["huruf"].items():
            print("  %-10s %s" % (per, h.get("penuh") or "%s inside a %s" % (h.get("dalam"), h.get("bekas"))))
        print("  blok       tepi: %s | condong: %s | baris: %s" % (d["blok"]["tepi"], d["blok"]["condong"], d["blok"]["sentuh"]))
        print("  ciri teras:", ", ".join("%s = %s" % (n, d["ciri"][n]["tong"]) for n in d["ciri_teras"]))
        sm = r.get("semakan")
        if sm:                                             # v1.6: garis setiap kata + borang mata
            for k in r.get("kata", []):
                gk = k.get("garis") or {}
                print("  kata %-10s %s" % (k["teks"][:10], "garis tidak diukur (%s)" % gk.get("sebab") if gk.get("garis_dasar") in (None, "tidak diukur")
                      else "naik %s, lengkung %s%% (%s), tirus %s, %s, yakin %s" % (
                          gk.get("sudut_dasar_darjah"), gk.get("lengkung_dasar_pct"), gk.get("garis_dasar"), gk.get("tirus_pct"),
                          gk.get("jenis_condong"), gk.get("keyakinan"))))
            print("  semakan mata lawan skrip: padan %d | hampir ambang %d | CANGGAH %d | mata sahaja %d | mata belum isi %d" % (
                sm["padan"], sm["hampir_ambang"], sm["canggah"], sm["mata_sahaja"], sm["belum_isi"]))
            for b in sm["butir"]:
                if b["status"] in ("CANGGAH", "mata belum isi"):
                    print("    %s: kata %d %s, %s: mata = %s, skrip = %s (yakin %s)" % (
                        b["status"], b["n"], b["kata"], b["medan"], b["mata"], b["skrip"], b["keyakinan"]))
            print("  gambar semakan: decode/semak/%s.jpg" % nama)
        for e in ralat_resipi:
            print("  BORANG RESIPI:", e)
        for t in terbit:
            print("  diterbitkan daripada resipi:", t)
        if tr:
            _cetak_tiru(tr)
        if not (mt.get("teks_rujukan") and mt.get("kelas_huruf")):
            print("  BELUM LENGKAP: medan mata kosong (jenis huruf dan teks). Frasa jenis huruf masih 'lettering'.")
        if mt.get("kata") and (mt.get("resipi") or {}):          # e4: resipi warna (SK17, + SK08 bayang) ke draf kad
            try:
                cmd_warna([nama])
            except SystemExit as e:
                print("  resipi warna TIDAK dibuat:", e)


def _cetak_tiru(tr):
    for m, x in tr["ringkas"].items():
        print("  boleh tiru %-7s %d / %d boleh | %d anggaran | %d tidak" % (m, x["boleh"], x["jumlah"], x["anggaran"], x["tidak"]))
    for b in tr["item"]:
        if any(v not in ("teruji", "teruji (sedikit)", "skrip 5b") for v in b["status"].values()):
            print("    %-8s %-5s %-44s %s%s" % (b["kumpulan"], b["kod"], b["nama"][:44],
                  " | ".join("%s: %s" % (m, v) for m, v in b["status"].items()) if len(set(b["status"].values())) > 1
                  else next(iter(b["status"].values())), (" (pada: %s)" % ", ".join(b["pada"])) if b.get("pada") else ""))


def _panel_tiru(gambar, tr):
    """Tambah jadual BOLEH TIRU di bawah gambar semakan."""
    from PIL import Image, ImageDraw, ImageFont
    if not Path(gambar).exists():
        return
    im = Image.open(gambar).convert("RGB")
    try:
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    W = {"teruji": (30, 120, 50), "teruji (sedikit)": (30, 120, 50), "skrip 5b": (30, 120, 50)}
    baris = [("b", "BOLEH TIRU? (sebelum jana; %s)" % tr["versi"], (0, 0, 0))]
    for m, x in tr["ringkas"].items():
        baris.append(("b", "  %s: %d / %d boleh, %d anggaran, %d tidak" % (m, x["boleh"], x["jumlah"], x["anggaran"], x["tidak"]), (0, 0, 0)))
    for b in tr["item"]:
        st = sorted(set(b["status"].values()))
        teks = " | ".join("%s: %s" % (m, v) for m, v in b["status"].items()) if len(st) > 1 else st[0]
        warna = W.get(st[0], (170, 100, 0) if st[0].startswith("anggaran") else (190, 30, 30)) if len(st) == 1 else (170, 100, 0)
        baris.append(("n", "  %-8s %s: %s%s" % (b["kumpulan"], b["nama"][:46], teks,
                                                 (" [%s]" % ", ".join(b["pada"])[:40]) if b.get("pada") else ""), warna))
    baris.append(("n", "  Hijau = teruji atau dibuat skrip. Jingga = anggaran (frasa lebih umum). Merah = belum / lemah / luar skop v1.3.", (90, 90, 90)))
    lebar = int(max([im.width] + [(f2 if g == "b" else f1).getlength(t) + 40 for g, t, _ in baris]))
    panel = Image.new("RGB", (lebar, 30 * len(baris) + 30), (255, 255, 255))
    dr = ImageDraw.Draw(panel)
    for j, (g, t, w) in enumerate(baris):
        dr.text((16, 14 + j * 30), t, fill=w, font=f2 if g == "b" else f1)
    out = Image.new("RGB", (lebar, im.height + panel.height), (255, 255, 255))
    out.paste(im, (0, 0))
    out.paste(panel, (0, im.height))
    out.save(gambar, quality=88)


def cmd_tiru(a):
    """Semakan boleh tiru tanpa decode semula: python3 enjin.py tiru <nama gambar> [model ...]"""
    import kamus
    nama, model = Path(a[0]).stem, tuple(a[1:]) or ("moss", "ernie", "klein3")
    r = json.loads((HERE / "decode" / (nama + ".json")).read_text())
    mf = HERE / "decode" / "mata" / (nama + ".json")
    if mf.exists():                                         # resipi terkini daripada fail mata
        r["mata"] = dict(r.get("mata") or {}, **{k: v for k, v in json.loads(mf.read_text()).items() if k in ("resipi", "kata")})
    df = HERE / "decode" / "kad" / (nama + ".json")
    tr = kamus.tiru(r, json.loads(df.read_text()) if df.exists() else None, model)
    print("== boleh tiru: %s" % nama)
    _cetak_tiru(tr)
    return tr


SEKATAN = "sekatan v1.0 (1 Dis 2026)"
_BOLEH = ("teruji", "teruji (sedikit)", "skrip 5b", "skrip SK06", "skrip langkah 6")
_RUJUKAN_SKRIP = {"LK": ("lengkung_baris1_pct", "SK16"), "TR": ("tirus_baris1_pct", "SK14")}  # skrip baris pertama sahaja


def _tiru_semasa(nama, model):
    """Semakan boleh tiru daripada fail TERKINI (rekod decode + fail mata + draf kad), tanpa mencetak."""
    import kamus
    r = json.loads((HERE / "decode" / (nama + ".json")).read_text())
    mf = HERE / "decode" / "mata" / (nama + ".json")
    if mf.exists():
        r["mata"] = dict(r.get("mata") or {}, **{k: v for k, v in json.loads(mf.read_text()).items() if k in ("resipi", "kata")})
    df = HERE / "decode" / "kad" / (nama + ".json")
    return r, kamus.tiru(r, json.loads(df.read_text()) if df.exists() else None, tuple(model))


def _halangan(kid, model=("moss", "ernie", "klein3")):
    """Senarai halangan sebelum jana bagi satu kad: [dict(kod, nama, pada, sebab, terima)].
    Pulang (senarai, nama gambar rujukan); (None, nama) jika kad tiada rekod decode (kad lama)."""
    rekod, nama = _rujukan(kid)
    if rekod is None:
        return None, nama
    rekod, tr = _tiru_semasa(nama, model)
    rs = (rekod.get("mata") or {}).get("resipi") or {}
    sf = HERE / "decode" / "sekatan" / (nama + ".json")
    terima = (json.loads(sf.read_text()).get("terima") if sf.exists() else None) or {}
    out = []

    def tambah(kod, nama_item, pada, sebab, boleh_terima=True):
        t = terima.get(kod) if boleh_terima else None
        out.append(dict(kod=kod, nama=nama_item, pada=pada, sebab=sebab, boleh_terima=boleh_terima, terima=t))

    if not isinstance(rs.get("zum"), dict) or not rs["zum"].get("tarikh"):
        tambah("ZUM", "gambar belum disemak pada saiz besar", None,
               "jalankan `enjin.py zum %s`, lihat setiap potongan, isi resipi.zum dalam mata/%s.json" % (nama, nama), False)
    if "tiada_kod" not in rs:
        tambah("TIADA_KOD", "borang belum menyatakan ciri tanpa kod kamus", None,
               "isi resipi.tiada_kod dalam mata/%s.json ([] jika tiada ciri tanpa kod)" % nama, False)
    for i, c in enumerate(rs.get("tiada_kod") or [], 1):
        tambah("X%d" % i, str(c), None, "tiada kod kamus: tiada frasa prompt dan tiada skrip")
    try:
        import asas
        ruj = asas.rujukan(kid)
    except Exception:  # noqa: BLE001
        ruj = {}
    import kad
    kata = sorted(rekod.get("kata") or [], key=lambda k: (k.get("kotak") or [0, 0])[1])
    baris1 = kata[0]["teks"] if kata else None
    for b in tr["item"]:
        teruk = {m: s for m, s in b["status"].items() if s not in _BOLEH and not s.startswith("anggaran")}
        if b["kod"] in _RUJUKAN_SKRIP and ruj.get(_RUJUKAN_SKRIP[b["kod"]][0]) is not None \
                and all(w == baris1 for w in (b.get("pada") or [])):
            teruk = {}                                          # skrip baris pertama menampung frasa yang lemah
        if teruk:
            tambah(b["kod"], b["nama"], b.get("pada"), "; ".join("%s: %s" % (m, s) for m, s in teruk.items()))
            continue
        if b["kod"] in _RUJUKAN_SKRIP:
            medan, sk = _RUJUKAN_SKRIP[b["kod"]]
            lain = [w for w in (b.get("pada") or []) if w != baris1]
            if ruj.get(medan) is None:
                tambah(b["kod"], b["nama"], b.get("pada"), "kad %s tiada rujukan.%s: %s tidak akan jalan" % (kid, medan, sk))
            elif lain:
                tambah(b["kod"] + "+", b["nama"] + " (bukan baris pertama)", lain,
                       "%s hanya membetulkan baris pertama ('%s')" % (sk, baris1))
        if b.get("laluan") == "kemasan":                          # warna / latar cerah / bayang: skrip langkah 6 perlu resipi kad
            rw = kad.KAD[kid].get("resipi_warna") or {}
            if b["kod"] == "BYG":
                if not (kad.BLOK[kid].get("rujukan") or {}).get("bayang"):
                    tambah(b["kod"], b["nama"], b.get("pada"), rw.get("bayang_amaran") or
                           "kad %s tiada rujukan.bayang: jalankan `enjin.py warna %s`" % (kid, nama))
                elif rw.get("bayang_amaran"):
                    tambah("BYG?", b["nama"] + " (padanan lemah)", b.get("pada"), rw["bayang_amaran"])
            elif not kad.KAD[kid].get("peta_kemasan"):
                tambah(b["kod"], b["nama"], b.get("pada"), "kad %s tiada resipi warna: jalankan `enjin.py warna %s`" % (kid, nama))
            elif rw.get("peranan_berbilang_warna") and b["kod"] == "W2":
                tambah("W2+", "satu peranan memakai dua warna", list(rw["peranan_berbilang_warna"]),
                       "; ".join(x for x in rw.get("amaran") or [] if x.startswith("peranan")))
        if b.get("laluan") == "tekstur" and not kad.KAD[kid].get("resipi_tekstur"):
            tambah(b["kod"], b["nama"], b.get("pada"), "kad %s tiada resipi_tekstur: SK06 tidak akan memasang tekstur ini" % kid)
    return out, nama


def _cetak_halangan(kid, hal, nama):
    """Cetak halangan; pulang bilangan yang masih menahan jana."""
    tahan = [h for h in hal if not h["terima"]]
    print("== %s: kad %s (%s): %d halangan, %d masih menahan jana" % (SEKATAN, kid, nama, len(hal), len(tahan)))
    for h in hal:
        if h["terima"]:
            tanda = "diterima pengguna %s: %s" % (h["terima"].get("tarikh"), h["terima"].get("sebab"))
        else:
            tanda = "TAHAN" if h["boleh_terima"] else "TAHAN (kerja Claude, bukan soalan pengguna)"
        print("  [%s] %s = %s%s\n        sebab: %s" % (tanda, h["kod"], h["nama"],
              (" (pada: %s)" % ", ".join(h["pada"])) if isinstance(h["pada"], list) and h["pada"] else "", h["sebab"]))
    return len(tahan)


def cmd_sekatan(a):
    """python3 enjin.py sekatan <Kxx> [model ...]"""
    hal, nama = _halangan(a[0], tuple(a[1:]) or ("moss", "ernie", "klein3"))
    if hal is None:
        print("kad %s: tiada rekod decode (kad lama); sekatan tidak berkenaan" % a[0])
        return 0
    return _cetak_halangan(a[0], hal, nama)


def cmd_terima(a):
    """python3 enjin.py terima <gambar> KOD[,KOD] --sebab "<jawapan pengguna>". HANYA selepas pengguna menjawab."""
    import datetime
    if "--sebab" not in a or len(a) < 4 or not a[a.index("--sebab") + 1].strip():
        sys.exit('Guna: enjin.py terima <gambar> KOD[,KOD] --sebab "<jawapan pengguna>" (sebab wajib: petik jawapan pengguna)')
    nama, kod, sebab = Path(a[0]).stem, a[1].split(","), a[a.index("--sebab") + 1]
    df = HERE / "decode" / "kad" / (nama + ".json")
    kid = json.loads(df.read_text()).get("id") if df.exists() else None
    if not kid:
        sys.exit("gambar %s belum didaftar sebagai kad (enjin.py lulus)" % nama)
    hal, _ = _halangan(kid)
    sah = {h["kod"]: h for h in hal if h["boleh_terima"]}
    tolak = [k for k in kod if k not in sah]
    if tolak:
        sys.exit("tidak boleh diterima: %s. Yang boleh: %s. ZUM dan TIADA_KOD ialah kerja Claude, bukan keputusan pengguna."
                 % (", ".join(tolak), ", ".join(sah) or "tiada"))
    sf = HERE / "decode" / "sekatan" / (nama + ".json")
    sf.parent.mkdir(exist_ok=True)
    d = json.loads(sf.read_text()) if sf.exists() else dict(versi=SEKATAN, gambar=nama, kad=kid, terima={})
    kini = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
    for k in kod:
        d["terima"][k] = dict(tarikh=kini, sebab=sebab, nama=sah[k]["nama"], status=sah[k]["sebab"])
    sf.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("direkod: pengguna menerima %s TANPA %s (%s)" % (kid, ", ".join(kod), sf.relative_to(HERE)))


def cmd_zum(a):
    """python3 enjin.py zum <gambar>: potongan dibesarkan untuk semakan mata (decode/zum/<nama>_<n>.jpg)."""
    from PIL import Image
    g = _gambar_rujukan(Path(a[0]).stem) if not Path(a[0]).exists() else Path(a[0])
    if not g or not Path(g).exists():
        sys.exit("gambar %s tidak dijumpai" % a[0])
    im = Image.open(g).convert("RGB")
    nama, (w, h) = Path(g).stem, im.size
    lajur = 2
    baris = max(2, min(4, int(round(h / (w / lajur)))))
    k = max(1, int(round(1400 / (w / lajur * 1.2))))            # potongan kira-kira 1400 px lebar
    (HERE / "decode" / "zum").mkdir(exist_ok=True)
    keluar = []
    for r in range(baris):
        for c in range(lajur):
            x0, y0 = int(c * w / lajur - (0.1 * w / lajur if c else 0)), int(r * h / baris - (0.1 * h / baris if r else 0))
            x1, y1 = min(w, int((c + 1) * w / lajur + 0.1 * w / lajur)), min(h, int((r + 1) * h / baris + 0.1 * h / baris))
            pot = im.crop((x0, y0, x1, y1))
            pot = pot.resize((pot.width * k, pot.height * k), Image.LANCZOS)
            f = HERE / "decode" / "zum" / ("%s_%d.jpg" % (nama, len(keluar) + 1))
            pot.save(f, quality=90)
            keluar.append(f)
    print("%d potongan (besar %dx, gambar asal %dx%d): %s" % (len(keluar), k, w, h, ", ".join(str(f.relative_to(HERE)) for f in keluar)))
    if w < 600:
        print("AMARAN: gambar asal hanya %d px lebar; zum tidak menambah butiran. Minta pengguna gambar yang lebih besar "
              "dan catat had ini dalam resipi.zum.catatan." % w)
    print("Lihat SETIAP potongan. Cari: bentuk huruf (stensil, garis luar, serif), tepi (kasar, kabur, semburan), tekstur dalam "
          "huruf dan kotak, titisan, bayang, garis dasar setiap baris (lengkung, tirus), hiasan kecil, font kedua. "
          "Kemudian isi resipi.zum dan resipi.tiada_kod dalam mata/%s.json." % nama)
    return keluar


def cmd_warna(a):
    """python3 enjin.py warna <gambar>: SK17 ukur warna setiap peranan (+ SK08 ukur bayang jika resipi ada BYG) ->
    resipi warna dalam draf kad (warna_kemasan, peta_kemasan, rujukan.bayang). Prompt TIDAK berubah (AI jana hitam putih)."""
    import SK17_warna_decode as S17
    nama = Path(a[0]).stem
    g = _gambar_rujukan(nama)
    rf, mf, df = HERE / "decode" / (nama + ".json"), HERE / "decode" / "mata" / (nama + ".json"), HERE / "decode" / "kad" / (nama + ".json")
    if not (g and Path(g).exists() and rf.exists() and mf.exists() and df.exists()):
        sys.exit("warna %s: perlu gambar upload, rekod decode, fail mata dan draf kad" % nama)
    mata = json.loads(mf.read_text())
    r = S17.ukur(str(g), json.loads(rf.read_text()), mata)
    if r.get("gagal"):
        sys.exit("SK17 gagal: %s" % r["gagal"])
    d = json.loads(df.read_text())
    kesan = [(h if isinstance(h, dict) else dict(kod=h)) for h in (mata.get("resipi") or {}).get("kesan") or []]
    byg = next((h for h in kesan if h["kod"] == "BYG"), None)
    d["blok"].setdefault("rujukan", {}).pop("bayang", None)
    if byg:
        import SK08_bayang as S08
        try:
            b = S08.ukur_rujukan(str(g))
        except Exception as e:  # noqa: BLE001
            b, r["bayang_amaran"] = None, "SK08 --ukur gagal: %s" % str(e)[:120]
        if b:
            pada = byg.get("pada")
            per = [pada] if isinstance(pada, str) else list(pada or [])
            per = [x for x in per if x in ("utama", "sokongan", "penyambung")] or [
                x for x, i in r["peta_kemasan"].items() if x != "hiasan" and r["warna_kemasan"]["dakwat"][i][2] in ("white", "light gray")]
            if not per:
                r["bayang_amaran"] = "tiada peranan berdakwat neutral untuk bayang dalam strok; nyatakan {kod: BYG, pada: peranan} dalam resipi"
            else:
                r["warna_kemasan"]["dakwat"].append(["%s bayang" % S17.nama(b["warna_ukur"])[0], b["warna_ukur"], S17.nama(b["warna_ukur"])[1]])
                r["peta_kemasan"]["bayang"] = len(r["warna_kemasan"]["dakwat"]) - 1
                d["blok"]["rujukan"]["bayang"] = dict(b, peranan=per, sumber="SK08 --ukur pada %s (enjin warna)" % Path(g).name)
                if b["iou"] < 0.3:
                    r["bayang_amaran"] = "padanan model bayang dengan gambar lemah (IoU %.2f < 0.30): bayang mungkin bukan jenis 'dalam strok'" % b["iou"]
    d["kad"]["warna_kemasan"], d["kad"]["peta_kemasan"] = r["warna_kemasan"], r["peta_kemasan"]
    d["kad"]["resipi_warna"] = dict(versi=r["versi"], polariti=r["polariti"], peranan_berbilang_warna=r["peranan_berbilang_warna"],
                                    amaran=r["amaran"], bayang_amaran=r.get("bayang_amaran"))
    df.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    (HERE / "decode" / "warna").mkdir(exist_ok=True)
    (HERE / "decode" / "warna" / (nama + ".json")).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n")
    print("== resipi warna %s (%s): %s; latar %s; dakwat %s; peta %s" % (nama, r["versi"], r["polariti"], r["warna_kemasan"]["latar"][1],
          ", ".join("%s %s" % (x[1], x[0]) for x in r["warna_kemasan"]["dakwat"]), r["peta_kemasan"]))
    for x in r["amaran"] + ([r["bayang_amaran"]] if r.get("bayang_amaran") else []):
        print("  AMARAN:", x)
    return r


def cmd_kemasan(a):
    """python3 enjin.py kemasan <batch> <Kxx><huruf ayat> [gaya S1..S6]: langkah 6 pada imej betul/<batch>/ (selepas QC):
    SK07 warna ikut resipi SK17 -> SK08 bayang (jika kad ada rujukan) -> SK06 tekstur + saiz cetak -> final/<batch>/."""
    batch, kod, gaya = a[0], a[1], (a[2] if len(a) > 2 else "S1")
    imej = sorted(str(f) for f in (HERE / "betul" / batch).glob("*/%s_s*.png" % kod))
    if not imej:
        sys.exit("tiada imej betul/%s/*/%s_s*.png (jalankan qc dahulu)" % (batch, kod))
    rc = subprocess.run([sys.executable, str(HERE / "skrip" / "kemasan.py"), kod[:-1], kod[-1], gaya,
                         str(HERE / "final" / batch), *imej]).returncode
    print("kemasan selesai rc=%d: final/%s/" % (rc, batch))
    return rc


def cmd_borang(a):
    """Gambar untuk BORANG MATA: gambar upload dibesarkan dengan kotak kata bernombor, TANPA angka skrip.
    Claude melihat gambar ini dan mengisi kata[i]["mata"] = {garis_dasar, condong, saiz, bekas} dalam
    decode/mata/<nama>.json SEBELUM menjalankan decode (supaya mata tidak terikut angka)."""
    import cv2
    for g in a:
        nama = Path(g).stem
        mf = HERE / "decode" / "mata" / (nama + ".json")
        mt = json.loads(mf.read_text()) if mf.exists() else {}
        if not mt.get("kata") and mt.get("teks_rujukan"):
            # gambar baris lurus tanpa kotak mata: kotak diambil daripada pecahan baris skrip (jika bilangannya padan)
            import SK09_decode as S9
            r = S9.decode(str(g), None, " ".join(mt["teks_rujukan"]), None, [(t, None) for t in mt["teks_rujukan"]])
            if r.get("kata"):
                mt["kata"] = [dict(teks=k["teks"], kotak=k["kotak"], peranan=None, kelas=None, auto_baris=True) for k in r["kata"]]
                mf.write_text(json.dumps(mt, ensure_ascii=False, indent=1) + "\n")
                print("  kotak baris automatik disimpan:", len(mt["kata"]))
            else:
                print("  TIADA kotak: bilangan baris skrip tidak padan dengan teks_rujukan; tanda kotak dengan mata")
        im = cv2.imread(str(g))
        F = max(1.0, 900.0 / im.shape[1])
        im = cv2.resize(im, None, fx=F, fy=F, interpolation=cv2.INTER_CUBIC)
        h, w = im.shape[:2]
        for i, k in enumerate(mt.get("kata") or []):
            x0, y0, x1, y1 = [int(v / 100 * d) for v, d in zip(k["kotak"], (w, h, w, h))]
            cv2.rectangle(im, (x0, y0), (x1, y1), (255, 200, 0), 1)
            cv2.circle(im, (x0 - 4, y0 + 14), 16, (0, 0, 0), -1)
            cv2.putText(im, str(i + 1), (x0 - 14, y0 + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
        out = HERE / "decode" / "borang" / (nama + ".jpg")
        out.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(out), im, [cv2.IMWRITE_JPEG_QUALITY, 88])
        print("borang:", out.relative_to(HERE), "| kata:", [k["teks"] for k in mt.get("kata") or []])
    import kamus
    print("BORANG RESIPI (v1.3): pilih kod daripada kamus gaya:")
    for g_ in kamus.KUMPULAN:
        print("  " + g_.upper() + ": " + " | ".join("%s = %s" % (e["kod"], e["nama"]) for e in kamus.KAMUS.values()
                                                 if e["kumpulan"] == g_ and g_ != "rawatan"))
    print("  (rawatan baris diterbitkan daripada borang garis; tambahan yang boleh ditaip: IT = italik)")
    print("Isi setiap kata: mata = {arah: mendatar | naik ke kanan | turun ke kanan, garis_dasar: lurus | melengkung ke atas | melengkung ke bawah | tidak sekata, "
          "condong: tiada | ricih | putar, saiz: sama | mengecil ke kanan | membesar ke kanan, bekas: ya | tidak}; "
          "'tidak pasti' dibenarkan.")


def cmd_lulus(a):
    nama, kid = Path(a[0]).stem, a[a.index("--id") + 1]
    import kad
    f = HERE / "decode" / "kad" / (nama + ".json")
    d = json.loads(f.read_text())
    if kid in kad.KAD and d.get("id") != kid:
        sys.exit("ID %s sudah dipakai oleh kad lain (%s). Pilih ID lain." % (kid, kad.KAD[kid]["nama"]))
    rf = HERE / "decode" / (nama + ".json")
    sm = (json.loads(rf.read_text()).get("semakan") if rf.exists() else None) or {}
    rekod = json.loads(rf.read_text()) if rf.exists() else {}
    if "--paksa" not in a and (not (rekod.get("mata") or {}).get("resipi") or rekod.get("resipi_ralat")):
        sys.exit("TIDAK didaftar: borang resipi (v1.3) belum lengkap untuk %s: %s. Isi 'resipi' dalam mata/%s.json dengan kod "
                 "kamus (python3 kamus.py --borang) dan jalankan decode semula." % (
                     nama, "; ".join(rekod.get("resipi_ralat") or ["tiada resipi"]), nama))
    if (sm.get("canggah") or sm.get("belum_isi")) and "--paksa" not in a:
        # v1.6: kad tidak didaftar selagi mata dan skrip bercanggah. Putuskan setiap satu dalam mata/<nama>.json:
        # kata[i]["putusan"] = {medan: nilai, "sebab": "..."} (keputusan pengguna), kemudian jalankan decode semula.
        sys.exit("TIDAK didaftar: %d CANGGAH dan %d medan mata belum isi dalam rekod decode %s. Putuskan dahulu "
                 "(mata/%s.json, kata[i]['putusan']) dan jalankan decode semula." % (
                     sm.get("canggah", 0), sm.get("belum_isi", 0), nama, nama))
    d["id"], d["lulus"] = kid, True
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("kad %s didaftar daripada draf %s (dimuat oleh kad.py)" % (kid, f.relative_to(HERE)))
    import importlib
    importlib.reload(kad)
    hal, nm = _halangan(kid)
    if hal and _cetak_halangan(kid, hal, nm):
        print("TANYA pengguna tentang setiap halangan di atas SEBELUM jana (lihat kepala enjin.py: SEKATAN).")



def cmd_jana(a):
    kod, batch, model = a[0], a[1], a[2:] or ["moss", "ernie"]
    hal, nm = _halangan(kod[:-1], tuple(model))
    if hal is None:
        print("kad %s: tiada rekod decode (kad lama); sekatan tidak berkenaan" % kod[:-1])
    elif _cetak_halangan(kod[:-1], hal, nm):
        sys.exit("JANA DITAHAN (%s). Tanya pengguna bagi setiap [TAHAN]; selesaikan kerja Claude (ZUM, TIADA_KOD). "
                 "Tiada pilihan paksa." % SEKATAN)
    env = dict(os.environ, IDS=kod, GEN_OUT=str(HERE / "raw" / batch), GEN_SEEDS=os.environ.get("GEN_SEEDS", "42,7"))
    # 1 Dis 2026 (keputusan pengguna): kanvas ikut nisbah gambar upload kad (lebar 768, tinggi gandaan 64).
    env.setdefault("GEN_W", "768")
    if "GEN_H" not in env:
        try:
            import kad
            ref = kad.KAD[kod[:-1]].get("ref")
            nis = json.loads((HERE / "decode" / (ref + ".json")).read_text())["kanvas"]["nisbah"]
            env["GEN_H"] = str(int(round(768 / nis / 64)) * 64)
        except Exception as e:  # noqa: BLE001
            env["GEN_H"] = "1024"
            print("nisbah kanvas tidak dibaca (%s): 768x1024" % e)
    print("kanvas jana %sx%s" % (env["GEN_W"], env["GEN_H"]))
    (HERE / "raw" / batch).mkdir(parents=True, exist_ok=True)
    rc = subprocess.run(["bash", str(HERE / "run_v12.sh"), *model], env=env).returncode
    print("jana selesai rc=%d; QC:" % rc)
    cmd_qc([batch, kod])
    if hal:
        print("== LAPOR kepada pengguna bersama hasil: ciri yang TIDAK ditiru dalam batch ini (diterima pengguna): "
              + "; ".join("%s = %s" % (h["kod"], h["nama"]) for h in hal if h["terima"]))


def cmd_qc(a):
    batch, kod = a[0], a[1]
    kid, aid = kod[:-1], kod[-1]
    import kad
    import SK10_banding as S10
    import SK12_ejaan as S12
    import SK09_decode as S9
    ayat, spec = S9.spec_kad(kod)
    ruj, nama_ruj = _rujukan(kid)
    baris = [t for t, _ in kad.AYAT[aid]["baris"]]
    hasil, kepingan = [], []
    for mdir in sorted((HERE / "raw" / batch).glob("*/")):
        imej = sorted(mdir.glob(kod + "_s*.png"))
        if not imej:
            continue
        keluar = HERE / "betul" / batch / mdir.name
        # v1.1 (30 Nov 2026): 5b dijalankan semula juga bila kad / rekod decode rujukan lebih baharu daripada hasil 5b
        # (dahulu hanya bila imej mentah berubah, jadi pembetulan kad tidak sampai ke 5b).
        sumber = [HERE / "kad.py"] + ([HERE / "decode" / (nama_ruj + ".json"), HERE / "decode" / "kad" / (nama_ruj + ".json")]
                                      if nama_ruj else [])
        t_kad = max([x.stat().st_mtime for x in sumber if x.exists()] or [0])
        perlu = [str(f) for f in imej if not (keluar / f.name).exists()
                 or (keluar / f.name).stat().st_mtime < max(f.stat().st_mtime, t_kad)]
        if perlu:
            subprocess.run([sys.executable, str(HERE / "skrip" / "betulkan.py"), kid, str(keluar), *perlu], check=False,
                           stdout=subprocess.DEVNULL)
        log5b = {}
        if (keluar / "log_5b.jsonl").exists():
            for l in (keluar / "log_5b.jsonl").read_text().splitlines():
                x = json.loads(l)
                log5b[Path(x["imej"]).name] = x
        for f in imej:
            ej = S12.semak(f, ayat, baris)
            b = keluar / f.name
            x5 = log5b.get(f.name, {})
            r = dict(model=mdir.name, imej=f.name, ejaan_auto=ej["hasil"], ejaan_hilang=ej["hilang"], ejaan_tambahan=ej["tambahan"] + ej["berulang"] + ej["bercantum"],
                     pembetulan_5b=("lulus" if x5.get("lulus") else "GAGAL: " + "; ".join(x5.get("gagal", []))) if x5 else "tiada log",
                     tindakan_5b=[k for k, v in (x5.get("tindakan") or {}).items() if v.get("jalan")])
            if ruj and b.exists():
                h = S10.banding(ruj, S9.decode(str(b), None, ayat, None, spec))
                r.update(ciri_teras=h["ciri_teras"], ciri_semua=h["ciri_semua"],
                         ciri_gagal=[(c["ciri"], c["jana"], c["rujukan"]) for c in h["ciri_gagal"]],
                         ubahan_seterusnya=h["ubahan_seterusnya_ciri"], skor_maklumat=h["skor"])
            else:
                r.update(ciri_teras=None, catatan_qc_b="tiada rekod decode rujukan: jalankan 'enjin.py decode <gambar>' dahulu")
            hasil.append(r)
            kepingan.append((b if b.exists() else f, "%s %s" % (mdir.name, f.stem.split("_")[-1]), r))
    if not hasil:
        sys.exit("tiada imej %s dalam raw/%s" % (kod, batch))
    (HERE / "banding").mkdir(exist_ok=True)
    out = HERE / "banding" / ("%s_%s_qc.json" % (batch, kod))
    out.write_text(json.dumps(dict(versi=VERSI, batch=batch, kod=kod, ayat=ayat, rujukan=nama_ruj,
                                   nota="QC automatik enjin: ejaan (menanda), 5b, QC B ikut ciri. QC A mata dan kelulusan pengguna belum; "
                                        "rekod keputusan mata dalam qc/<batch>.json.", imej=hasil), ensure_ascii=False, indent=1) + "\n")
    _helaian(kepingan, _gambar_rujukan(nama_ruj) if nama_ruj else None, HERE / "banding" / ("%s_%s_helaian.jpg" % (batch, kod)))
    print("== QC enjin %s %s: %d imej | rujukan %s" % (batch, kod, len(hasil), nama_ruj))
    for r in hasil:
        print("  %-8s %-14s ejaan: %-10s 5b: %-6s ciri teras: %s%s" % (
            r["model"], r["imej"], r["ejaan_auto"], r["pembetulan_5b"][:5], r.get("ciri_teras"),
            (" | gagal: " + ", ".join("%s (%s, rujukan %s)" % tuple(c) for c in r["ciri_gagal"][:3])) if r.get("ciri_gagal") else ""))
    ub = [r["ubahan_seterusnya"] for r in hasil if r.get("ubahan_seterusnya")]
    if ub:
        from collections import Counter
        c = Counter((u["ciri"], u["frasa_sasaran"] or u["ke"]) for u in ub).most_common(1)[0]
        print("  ubahan seterusnya paling kerap: %s -> %s (%d / %d imej)" % (c[0][0], c[0][1], c[1], len(hasil)))
    print("  fail:", out.relative_to(HERE), "+ helaian", "banding/%s_%s_helaian.jpg" % (batch, kod))
    print("  SETERUSNYA (mata): semak setiap imej pada helaian (QC A), rekod dalam qc/%s.json, kemudian belajar.py dan belajar_sk.py" % batch)


def _helaian(kepingan, rujukan, keluar):
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    W, H = 384, 512
    sel = []
    if rujukan:
        sel.append((rujukan, "UPLOAD (rujukan)", None))
    sel += kepingan
    lajur = min(6, len(sel))
    baris = (len(sel) + lajur - 1) // lajur
    sh = Image.new("RGB", (lajur * (W + 10) + 10, baris * (H + 84) + 10), "white")
    for i, (f, tajuk, r) in enumerate(sel):
        im = Image.open(f).convert("RGB")
        im.thumbnail((W, H))
        x, y = 10 + (i % lajur) * (W + 10), 10 + (i // lajur) * (H + 84)
        d = ImageDraw.Draw(sh)
        d.text((x, y), "%d. %s" % (i, tajuk) if r else tajuk, fill=(0, 0, 0), font=F)
        if r:
            d.text((x, y + 26), "ejaan: %s | ciri teras %s" % (r["ejaan_auto"], r.get("ciri_teras")), fill=(70, 70, 70), font=f2)
            if r.get("ciri_gagal"):
                d.text((x, y + 48), ("gagal: " + ", ".join(c[0].replace("_", " ") for c in r["ciri_gagal"][:3]))[:40], fill=(170, 30, 30), font=f2)
        sh.paste(im, (x, y + 76))
    sh.save(keluar, quality=86)


if __name__ == "__main__":
    a = sys.argv[1:]
    perintah = dict(borang=cmd_borang, decode=cmd_decode, tiru=cmd_tiru, lulus=cmd_lulus, jana=cmd_jana, qc=cmd_qc, zum=cmd_zum, sekatan=cmd_sekatan, terima=cmd_terima, warna=cmd_warna, kemasan=cmd_kemasan)
    if not a or a[0] not in perintah:
        sys.exit(__doc__)
    perintah[a[0]](a[1:])
