"""Ujian liputan Design v1.3 (1 Dis 2026, keputusan pengguna: v1.3 mesti sedia untuk berjenis-jenis gambar upload).

Bagi SETIAP gambar upload: senarai kod kamus (borang resipi penuh decode/mata/<gambar>.json jika ada; jika tidak, kod kasar
decode/liputan/kasar.json) -> laluan setiap kod -> berapa boleh ditiru. Kemudian: kod tanpa laluan disusun ikut kekerapan
(= senarai kerja). Laluan dikira "boleh" = prompt / anggaran / skrip / tekstur; "tidak" = belum / luar. Ini liputan KAMUS
dan LALUAN, bukan bukti imej jana menyerupai rujukan: bukti lemah (satu penilai mata, kod kasar tanpa zum).
Guna: python3 skrip/liputan.py   -> decode/liputan/ringkasan.json + cetakan
"""
import collections, glob, json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import kamus

BOLEH = ("prompt", "anggaran", "skrip", "tekstur", "kemasan")


def kod_gambar():
    out = {}
    for f in sorted(glob.glob(os.path.join(HERE, "decode", "mata", "IMG_*.json"))):
        m = json.load(open(f))
        if not m.get("resipi"):
            continue
        r = dict(mata=m, kata=[])
        nama = os.path.basename(f)[:-5]
        rf = os.path.join(HERE, "decode", nama + ".json")
        if os.path.exists(rf):
            r["kata"] = json.load(open(rf)).get("kata") or []
        out[nama] = dict(sumber="borang", kod=["%s:%s" % k for k in kamus.item_resipi(r)]
                         + ["tiada_kod:" + str(x) for x in m["resipi"].get("tiada_kod") or []])
    for nama, kod in json.load(open(os.path.join(HERE, "decode", "liputan", "kasar.json")))["gambar"].items():
        out.setdefault(nama, dict(sumber="kasar", kod=kod))
    return out


def main():
    g = kod_gambar()
    kira, baris = collections.Counter(), []
    for nama, d in sorted(g.items()):
        tidak = []
        for k in d["kod"]:
            kump, kod = k.split(":", 1)
            e = kamus.entri(kump, kod) if kump != "tiada_kod" else None
            if not e or e["laluan"] not in BOLEH:
                tidak.append(k)
                kira[(k, e["nama"] if e else kod, e["laluan"] if e else "tiada kod")] += 1
        baris.append(dict(gambar=nama, sumber=d["sumber"], jumlah=len(d["kod"]), boleh=len(d["kod"]) - len(tidak), tidak=tidak))
    penuh = sum(1 for b in baris if not b["tidak"])
    bw = sum(1 for b in baris if all(t.split(":")[1] in ("W2", "BYG", "GRD", "LCR") for t in b["tidak"]))
    kerja = [dict(kod=k, nama=n, laluan=l, gambar=c) for (k, n, l), c in kira.most_common()]
    ring = dict(versi="liputan v1.0 (1 Dis 2026)", kamus=kamus.VERSI.split('"')[0][:10], gambar=len(baris),
                borang_penuh=sum(b["sumber"] == "borang" for b in baris), kod_kasar=sum(b["sumber"] == "kasar" for b in baris),
                semua_kod_ada_laluan=penuh, hanya_tinggal_warna_bayang_polariti=bw,
                item=sum(b["jumlah"] for b in baris), item_boleh=sum(b["boleh"] for b in baris), kerja=kerja, baris=baris)
    json.dump(ring, open(os.path.join(HERE, "decode", "liputan", "ringkasan.json"), "w"), ensure_ascii=False, indent=1)
    print("%d gambar (%d borang penuh, %d kod kasar); item %d / %d ada laluan" % (len(baris), ring["borang_penuh"], ring["kod_kasar"], ring["item_boleh"], ring["item"]))
    print("gambar semua kod ada laluan: %d; hanya tinggal warna / bayang / polariti: %d" % (penuh, bw))
    for k in kerja:
        print("  %2d gambar  %-14s %-8s %s" % (k["gambar"], k["kod"], k["laluan"], k["nama"][:70]))


if __name__ == "__main__":
    main()
