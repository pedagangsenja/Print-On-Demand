"""Enjin Design v1.3 (hitam putih): satu pintu masuk yang memakai decode dan QC baharu. Versi 1.4, 1 Dis 2026.
v1.4 (1 Dis 2026, keputusan pengguna): `jana` BERHENTI jika semakan boleh tiru menunjukkan ciri susunan / huruf / rawatan /
  bekas luar skop, belum atau HILANG; `--teruskan` hanya selepas pengguna bersetuju.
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
VERSI = "enjin v1.4"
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
        d = S11.draf_kad(r)
        tr = kamus.tiru(r, d) if mt.get("resipi") else None
        if tr:
            r["boleh_tiru"] = dict(versi=tr["versi"], ringkas=tr["ringkas"],
                                   tidak=[dict(kod=b["kod"], nama=b["nama"], pada=b["pada"], status=b["status"]) for b in tr["item"]
                                          if any(v not in ("teruji", "teruji (sedikit)", "skrip 5b") for v in b["status"].values())])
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


TIDAK_TIRU = ("luar skop", "belum", "HILANG")
CIRI_UTAMA = ("susunan", "huruf", "rawatan", "bekas")


def sekat_tiru(kid, model):
    """v1.4 (1 Dis 2026, keputusan pengguna selepas K62l): BERHENTI sebelum jana jika semakan boleh tiru menunjukkan
    ciri susunan / huruf / rawatan / bekas 'luar skop', 'belum' atau 'HILANG' bagi mana-mana model yang dijana.
    (IMG_5846: lencana bulat 'luar skop' dan lengkung 'belum', tetapi 6 imej tetap dijana, ~70 minit sia-sia.)
    Pulang senarai sekatan (kosong = boleh jana). Hiasan / ikon / kesan / warna hanya amaran."""
    try:
        _, nama = _rujukan(kid)
    except KeyError:
        return [(True, "kad %s tiada dalam kad.py: semakan boleh tiru tidak dapat dibuat" % kid)]
    f = HERE / "decode" / "tiru" / ((nama or "") + ".json")
    if not nama or not f.exists():
        return []
    sek = []
    for it in json.loads(f.read_text()).get("item") or []:
        st = {m: it.get("status", {}).get(m) for m in model if it.get("status", {}).get(m) in TIDAK_TIRU}
        if st:
            sek.append((it["kumpulan"] in CIRI_UTAMA, "%s %s %s (%s)%s" % (it["kumpulan"], it["kod"], it.get("nama", ""),
                       ", ".join("%s: %s" % x for x in st.items()), " pada " + ", ".join(it["pada"]) if it.get("pada") else "")))
    return sek


def cmd_jana(a):
    teruskan = "--teruskan" in a
    a = [x for x in a if x != "--teruskan"]
    kod, batch, model = a[0], a[1], a[2:] or ["moss", "ernie"]
    sek = sekat_tiru(kod[:-1], model)
    for utama, t in sek:
        print(("  SEKAT  " if utama else "  amaran ") + t)
    if any(u for u, _ in sek) and not teruskan:
        sys.exit("BERHENTI sebelum jana (enjin v1.4): ciri susunan / huruf / rawatan / bekas di atas tidak boleh ditiru. "
                 "Lapor kepada pengguna dahulu; jalankan semula dengan --teruskan HANYA selepas pengguna bersetuju.")
    env = dict(os.environ, IDS=kod, GEN_OUT=str(HERE / "raw" / batch), GEN_SEEDS=os.environ.get("GEN_SEEDS", "42,7"))
    (HERE / "raw" / batch).mkdir(parents=True, exist_ok=True)
    rc = subprocess.run(["bash", str(HERE / "run_v12.sh"), *model], env=env).returncode
    print("jana selesai rc=%d; QC:" % rc)
    cmd_qc([batch, kod])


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
    perintah = dict(borang=cmd_borang, decode=cmd_decode, tiru=cmd_tiru, lulus=cmd_lulus, jana=cmd_jana, qc=cmd_qc)
    if not a or a[0] not in perintah:
        sys.exit(__doc__)
    perintah[a[0]](a[1:])
