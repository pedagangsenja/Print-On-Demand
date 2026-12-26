#!/usr/bin/env python3
"""Bina 24 gambar pin 2:3 (1000x1500 JPEG) daripada bilik My mockup + pin.json, kemudian semak: teks jalur, had aksara, format jualan, pendua, poster penuh.
Guna: python3 bina_pin_v3.py <folder kerja> <folder keluar> [175-3 28-1 ...]
Folder kerja perlu: fonts/jost-latin.woff2 dan fonts/instrument-sans-latin.woff2 (OFL, dari tema) serta d/<slug>-<4x5|11x14|3x4|2x3>.jpg (fail cetak sebenar, dikecilkan).
MOCKUP_DIR = folder my-mockup (senarai.json, bilik/, halangan/). Perlu opencv-python, numpy, node + playwright."""
import hashlib, html, json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
SINI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [SINI, os.path.join(SINI, "..", "mockup-ai")]
from pin_data_v3 import BOARD, PIN
from tampal import tampal

M = os.environ.get("MOCKUP_DIR", "/mnt/project-files/mockup-ai/my-mockup")
S = {x["id"]: x for x in json.load(open(f"{M}/senarai.json"))}
NISBAH = {"8x10": "4x5", "16x20": "4x5", "11x14": "11x14", "18x24": "3x4", "24x36": "2x3"}
W, H, JALUR = 1000, 1500, 280
WARNA = [("#F3F4F1", "#17201C", "#57605B"), ("#EFE7DA", "#241D15", "#6A5D4C"), ("#17201C", "#FFFFFF", "#C9CFCB")]
LARANG = [re.compile(p, re.I) for p in (r"\b(?<!un)framed\s+(?:[\w-]+\s+){0,2}(?:print|poster|art|wall)", r"\b(?:comes with|includes|including|with) (?:a |the )?frame\b", r"\b(?:canvas|metal|acrylic)\b")]
TPL = """<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:Jost;font-weight:600;src:url(fonts/jost-latin.woff2)}}
@font-face{{font-family:Inst;font-weight:400 700;src:url(fonts/instrument-sans-latin.woff2)}}
*{{margin:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;display:flex;flex-direction:{dir};background:{bg};color:{ink};overflow:hidden}}
img{{width:{W}px;height:{ih}px;display:block;flex:none}}
.b{{flex:1;min-height:0;padding:0 56px;display:flex;flex-direction:column;justify-content:center}}
.t{{font:600 __TS__px/1 Jost;letter-spacing:-.015em;white-space:nowrap}}
.f{{font:500 40px/1.2 Inst;margin-top:20px;white-space:nowrap}}
.w{{font:500 34px/1 Inst;color:{sub};margin-top:20px}}
</style><body><img src="src/{nm}.png"><div class="b"><div class="t">{jt}</div><div class="f">Printed poster or digital download</div><div class="w">wallmotto.com</div></div>"""


def kotak(x, w, h, isi, ay, ax, B=1920, T=2880):
    """Potongan nisbah w:h daripada bilik; poster + bingkai (atau klip / pita di atas poster tanpa bingkai) sentiasa penuh di dalam."""
    q = np.array(x["Q"], float)
    a, b = q.min(0)
    c, d = q.max(0)
    p = c - a
    tb = x["bingkai"] == "Tanpa bingkai"
    g = (.01 if tb else .042) * p
    a, b, c, d = a - g, b - (.075 * p if tb else g), c + g, d + g
    ch = min(max((d - b) / isi, (c - a) / isi * h / w), T, B * h / w)
    cw = ch * w / h
    X = min(max(a - ax * (cw - (c - a)), 0), B - cw)
    Y = min(max(b - ay * (ch - (d - b)), 0), T - ch)
    jidar = min((a - X) / cw, (X + cw - c) / cw, (b - Y) / ch, (Y + ch - d) / ch)
    luas = abs(sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4))) / 2 / (cw * ch)
    return (X, Y, cw, ch), jidar, luas


def gambar(a):
    kerja, pid, n, slug, m, susun, isi, ay, ax = a
    x, ih = S[m], H if susun == "penuh" else H - JALUR
    h = f"{M}/halangan/{m}.png"
    D = cv2.imread(f"{kerja}/d/{slug}-{NISBAH[x['saiz']]}.jpg")
    o, _ = tampal(cv2.imread(f"{M}/bilik/{m}.jpg"), np.array(x["Q"], float), D, had=x.get("had", 9.), H=cv2.imread(h, 0) if os.path.exists(h) else None)
    (X, Y, cw, ch), jidar, luas = kotak(x, W, ih, isi, ay, ax)
    p, q, r, s = [int(round(v)) for v in (X, Y, X + cw, Y + ch)]
    cv2.imwrite(f"{kerja}/src/p{pid}-pin-{n}.png", cv2.resize(o[q:s, p:r], (W, ih), interpolation=cv2.INTER_AREA if cw >= W else cv2.INTER_CUBIC))
    return round(luas * ih / H, 2), round(jidar, 3), round(cw / W, 2)


def main(kerja, keluar, mahu):
    os.makedirs(f"{kerja}/src", exist_ok=True)
    os.makedirs(keluar, exist_ok=True)
    K = [(pid, n, slug, p) for pid, (slug, ps) in PIN.items() for n, p in enumerate(ps, 1)]
    buat = [k for k in K if not mahu or f"{k[0]}-{k[1]}" in mahu]
    with ProcessPoolExecutor(4) as ex:
        ukur = dict(zip([k[:2] for k in buat], ex.map(gambar, [(kerja, pid, n, slug, *p[:5]) for pid, n, slug, p in buat])))
    salah, lukis, sumber = [], [], {}
    for pid, n, slug, p in buat:
        nm, susun = f"p{pid}-pin-{n}", p[1]
        sumber[nm] = f"{kerja}/src/{nm}.png"
        if susun != "penuh":
            bg, ink, sub = WARNA[p[5]]
            sumber[nm] = f"{kerja}/src/{nm}-j.png"
            lukis.append({"png": sumber[nm], "html": TPL.format(W=W, H=H, ih=H - JALUR, dir="column" if susun == "bawah" else "column-reverse", bg=bg, ink=ink, sub=sub, nm=nm, jt=html.escape(p[6]))})
    if lukis:
        json.dump(lukis, open(f"{kerja}/_k.json", "w"))
        r = json.loads(subprocess.run(["node", f"{SINI}/jalur.js", f"{kerja}/_k.json"], capture_output=True, text=True, check=True).stdout)
        salah += [f"{a}: teks jalur melimpah" for a, _, ok in r if not ok]
    for nm, s in sumber.items():
        cv2.imwrite(f"{keluar}/{nm}.jpg", cv2.imread(s), [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_OPTIMIZE, 1])
    rekod = []
    for pid, n, slug, p in K:
        m, susun, _, _, _, _, jt, papan, tajuk, huraian, ayat, alt = p
        nm, f = f"p{pid}-pin-{n}", f"{keluar}/p{pid}-pin-{n}.jpg"
        ih = H if susun == "penuh" else H - JALUR
        _, jidar, luas = kotak(S[m], W, ih, *p[2:5])
        huraian = f"{huraian} {ayat}"
        if jt:
            alt = f"{alt} Text on the image: {jt}. Printed poster or digital download. wallmotto.com"
        if len(tajuk) > 100 or len(huraian) > 800 or not alt or len(alt) > 500:
            salah.append(f"{nm}: had aksara")
        if any(r.search(" ".join((tajuk, huraian, alt, jt))) for r in LARANG):
            salah.append(f"{nm}: sebut format yang tidak dijual")
        if jidar < .03:
            salah.append(f"{nm}: bingkai terlalu dekat dengan tepi ({jidar:.3f})")
        if cv2.imread(f).shape[:2] != (H, W):
            salah.append(f"{nm}: saiz gambar")
        rekod.append(dict(pid=pid, n=n, fail=f"{nm}.jpg", slug=slug, bilik=m, susun=susun, jalur=jt, luas_poster=round(luas * ih / H, 2), board=papan, board_id=BOARD[papan],
                          title=tajuk, description=huraian, alt_text=alt, hash=hashlib.sha256(open(f, "rb").read()).hexdigest()))
    for f in ("title", "description", "alt_text", "hash", "bilik"):
        if len({r[f] for r in rekod}) != len(rekod):
            salah.append(f"{f} berulang")
    awal = {}
    for r in rekod:
        awal.setdefault(r["title"][:20].lower(), []).append(r["fail"])
    salah += [f"20 aksara pertama tajuk sama: {v}" for v in awal.values() if len(v) > 1]
    json.dump(rekod, open(f"{keluar}/pin.json", "w"), indent=1, ensure_ascii=False)
    print(len(rekod), "pin; poster / pin", min(r["luas_poster"] for r in rekod), "-", max(r["luas_poster"] for r in rekod), "; dibina", len(ukur), "; salah:", salah or "tiada")
    return not salah


if __name__ == "__main__":
    sys.exit(0 if main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), set(sys.argv[3:])) else 1)
