"""SK17 Decode warna ikut peranan (Design v1.3, langkah 1u). Versi 1.0, 1 Dis 2026. SK baharu (keputusan pengguna 1 Dis 2026:
warna, latar cerah dan bayang masuk v1.3; ujian liputan: 19 / 33 gambar upload berbilang warna, 6 latar cerah).

Sebab: SK09 mengukur palet gambar (latar, dakwat) tetapi TIDAK tahu kata mana memakai dakwat mana; SK11 menulis kad
putih atas hitam sahaja; SK07 (langkah 6) perlukan peta peranan -> dakwat. Skrip ini menyambung ketiga-tiganya.

Kaedah: bagi setiap kata dalam borang mata (kotak %, peranan): piksel dalam kotak yang jauh daripada warna latar =
dakwat; setiap piksel dipadankan dengan dakwat palet SK09 yang terdekat; dakwat terbanyak = warna kata itu (kata dalam
bekas: warna terbanyak = warna BEKAS; hurufnya lubang latar atau dakwat kedua). Peranan -> dakwat terbanyak antara
kata peranan itu. Hiasan = dakwat terbanyak di luar semua kotak kata. Polariti = latar cerah atau gelap.
Hasil = resipi warna untuk kad (BUKAN prompt; AI tetap jana hitam putih): warna_kemasan {latar, dakwat},
peta_kemasan {peranan: nombor dakwat}; dibaca SK07 (v1.4) dalam langkah 6.
Amaran (jadi halangan sekatan): satu peranan memakai dua warna (SK07 mewarna ikut peranan, jadi satu sahaja ditiru);
kata tanpa piksel dakwat; kotak kata bertindih > 50%.
Had (bukti lemah): kotak kata diisi mata; gradien dan tekstur dibaca sebagai dakwat terdekat; nama warna kasar (HSV).

Guna: python3 SK17_warna_decode.py <gambar> <rekod decode.json> <mata.json>   -> JSON
"""
import colorsys
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ID, VERSI = "SK17", "SK17 v1.0 (1 Dis 2026)"
JARAK_LATAR = 55.0          # jarak RGB minimum daripada latar untuk dikira dakwat


def _rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def nama(h):
    """Nama kasar (Melayu, Inggeris) satu warna hex."""
    r, g, b = _rgb(h) / 255
    hh, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s < 0.14:
        return (("hitam", "black") if v < 0.22 else ("kelabu gelap", "dark gray") if v < 0.5 else
                ("kelabu cerah", "light gray") if v < 0.8 else ("putih", "white"))
    if v < 0.2:
        return "hitam", "black"
    d = hh * 360
    asas = (("merah", "red") if d < 15 or d >= 345 else ("jingga", "orange") if d < 38 else ("kuning", "yellow") if d < 65
            else ("hijau", "green") if d < 165 else ("biru kehijauan", "teal") if d < 195 else ("biru", "blue") if d < 255
            else ("ungu", "purple") if d < 290 else ("merah jambu", "pink"))
    if asas[1] in ("orange", "yellow") and s < 0.35 and v > 0.75:
        return "krim", "cream"
    if asas[1] == "orange" and v < 0.6:
        return "perang", "brown"
    return ((asas[0] + " gelap", "dark " + asas[1]) if v < 0.5 else (asas[0] + " pucat", "pale " + asas[1]) if s < 0.4
            else asas)


def ukur(gambar, rekod, mata):
    rgb = np.asarray(Image.open(gambar).convert("RGB"), float)
    H, W = rgb.shape[:2]
    w = rekod["warna"]
    latar = _rgb(w["latar"])
    dak = [d["hex"] for d in w.get("dakwat") or []]
    if not dak:
        return dict(skrip=ID, versi=VERSI, gagal=["rekod decode tiada dakwat"])
    D = np.stack([_rgb(h) for h in dak])
    ink = np.linalg.norm(rgb - latar, axis=2) > JARAK_LATAR
    dekat = np.argmin(np.linalg.norm(rgb[:, :, None, :] - D[None, None], axis=3), axis=2)
    kata, amaran, luar = [], [], ink.copy()
    kotak_px = []
    for k in mata.get("kata") or []:
        x0, y0, x1, y1 = k["kotak"]
        a, b, c, d = int(x0 / 100 * W), int(y0 / 100 * H), int(np.ceil(x1 / 100 * W)), int(np.ceil(y1 / 100 * H))
        kotak_px.append((a, b, c, d))
        m = ink[b:d, a:c]
        luar[b:d, a:c] = False
        if m.sum() < 20:
            amaran.append("kata '%s': tiada piksel dakwat dalam kotak" % k["teks"])
            kata.append(dict(teks=k["teks"], peranan=k.get("peranan"), dakwat=None))
            continue
        kira = np.bincount(dekat[b:d, a:c][m], minlength=len(dak)) / m.sum() * 100
        tertib = np.argsort(-kira)
        berbekas = bool((k.get("resipi") or {}).get("bekas")) or (k.get("mata") or {}).get("bekas") == "ya"
        e = dict(teks=k["teks"], peranan=k.get("peranan"), dakwat=int(tertib[0]), hex=dak[tertib[0]],
                 kongsi_pct=round(float(kira[tertib[0]]), 1), berbekas=berbekas)
        if len(dak) > 1 and kira[tertib[1]] >= 25:
            e["dakwat_kedua"] = dict(dakwat=int(tertib[1]), hex=dak[tertib[1]], kongsi_pct=round(float(kira[tertib[1]]), 1))
        if berbekas:
            e["huruf_dalam_bekas"] = e.get("dakwat_kedua", {}).get("hex") or "lubang latar"
        kata.append(e)
    for i, p in enumerate(kotak_px):
        for j, q in enumerate(kotak_px[:i]):
            ix = max(0, min(p[2], q[2]) - max(p[0], q[0])) * max(0, min(p[3], q[3]) - max(p[1], q[1]))
            kecil = min((p[2] - p[0]) * (p[3] - p[1]), (q[2] - q[0]) * (q[3] - q[1]))
            if kecil and ix / kecil > 0.5:
                amaran.append("kotak kata '%s' dan '%s' bertindih > 50%%: warna mungkin tertukar" % (kata[i]["teks"], kata[j]["teks"]))
    peta, pecah = {}, {}
    for r in ("utama", "sokongan", "penyambung"):
        idx = [e["dakwat"] for e in kata if e.get("peranan") == r and e["dakwat"] is not None]
        if not idx:
            continue
        peta[r] = int(np.bincount(idx).argmax())
        if len(set(idx)) > 1:
            pecah[r] = {e["teks"]: e["hex"] for e in kata if e.get("peranan") == r and e["dakwat"] is not None}
            amaran.append("peranan %s memakai %d warna (%s): langkah 6 mewarna ikut peranan, hanya %s ditiru" % (
                r, len(set(idx)), ", ".join("%s %s" % kv for kv in pecah[r].items()), dak[peta[r]]))
    if luar.sum() > 0.002 * H * W:
        peta["hiasan"] = int(np.bincount(dekat[luar], minlength=len(dak)).argmax())
    else:
        peta["hiasan"] = peta.get("utama", 0)
    for r in ("utama", "sokongan", "penyambung"):
        peta.setdefault(r, peta.get("utama", 0))
    guna = sorted(set(peta.values()))                         # buang dakwat palet yang tidak dipakai mana-mana peranan
    semula = {lama: baru for baru, lama in enumerate(guna)}
    terang = float(latar.mean())
    return dict(skrip=ID, versi=VERSI, gambar=Path(gambar).name, polariti="latar cerah" if terang >= 128 else "latar gelap",
                warna_kemasan=dict(latar=[nama(w["latar"])[0], w["latar"], nama(w["latar"])[1]],
                                   dakwat=[[nama(dak[i])[0], dak[i], nama(dak[i])[1]] for i in guna]),
                peta_kemasan={r: semula[i] for r, i in peta.items()}, peranan_berbilang_warna=pecah, kata=kata, amaran=amaran)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    print(json.dumps(ukur(sys.argv[1], json.load(open(sys.argv[2])), json.load(open(sys.argv[3]))), ensure_ascii=False, indent=1))
