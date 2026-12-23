#!/usr/bin/env python3
"""Bina 24 gambar pin 2:3 (1000x1500 JPEG) + pin.json dari pin_data.py.
Poster besar (kira-kira 80% tinggi kotak mockup), tiga susunan; semakan automatik: teks, had aksara, format jualan, pendua.
Guna: python3 bina_pin_v2.py <folder kerja> <folder mockup 3D> <folder mockup galeri> <data.json mockup-3d>
Folder kerja perlu fonts/jost-latin.woff2 dan fonts/instrument-sans-latin.woff2 (OFL)."""
import hashlib, html, json, os, re, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pin_data import BOARD, F, PIN

W, H, JALUR = 1000, 1500, 280
ISI = {"3d:T125-76": .68}  # poster lebih kecil dalam bilik ini supaya bilik masih nampak; lain .82
WARNA = [("#F3F4F1", "#17201C", "#57605B"), ("#EFE7DA", "#241D15", "#6A5D4C"), ("#17201C", "#FFFFFF", "#C9CFCB")]
LARANG = re.compile(r"\bframed\s+(?:\w+\s+)?(?:print|poster|art|wall)|\bcanvas\b|\bmetal\b|\b(?:comes|includes|with) (?:a )?frame\b", re.I)
TPL = """<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:Jost;font-weight:600;src:url(fonts/jost-latin.woff2)}}
@font-face{{font-family:Inst;font-weight:400 700;src:url(fonts/instrument-sans-latin.woff2)}}
*{{margin:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;display:flex;flex-direction:{dir};background:{bg};color:{ink};overflow:hidden}}
img{{width:{W}px;height:{ih}px;display:block;flex:none}}
.b{{flex:1;min-height:0;padding:0 56px;display:flex;flex-direction:column;justify-content:center}}
.t{{font:600 {ts}px/1 Jost;letter-spacing:-.015em;white-space:nowrap}}
.f{{font:500 40px/1.2 Inst;margin-top:20px;white-space:nowrap}}
.w{{font:500 34px/1 Inst;color:{sub};margin-top:20px}}
</style><body><img src="{img}">{jalur}"""


def potong(im, kotak, w, h, isi):
    """Potong nisbah w:h supaya tinggi poster = `isi` tinggi potongan (tidak pernah memotong poster)."""
    B, T = im.size
    x0, y0, x1, y1 = kotak[0] * B, kotak[1] * T, kotak[2] * B, kotak[3] * T
    ch = min(T, max((y1 - y0) / isi, (x1 - x0) / .86 * h / w))
    cw = ch * w / h
    if cw > B:
        cw, ch = B, B * h / w
    cx = min(max((x0 + x1) / 2 - cw / 2, 0), B - cw)
    cy = min(max((y0 + y1) / 2 - ch / 2, 0), T - ch)
    assert cx <= x0 and cx + cw >= x1 and cy <= y0 and cy + ch >= y1, "poster terpotong"
    luas = (x1 - x0) * (y1 - y0) / (cw * ch)
    return im.crop([round(v) for v in (cx, cy, cx + cw, cy + ch)]).resize((w, h), Image.LANCZOS), luas


def main(kerja, d3, galeri, data):
    from playwright.sync_api import sync_playwright
    for f in ("out", "src"):
        os.makedirs(f"{kerja}/{f}", exist_ok=True)
    Q = {t: d["qo"] for t, d in json.load(open(data)).items()}
    rekod, salah, k = [], [], 0
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for pid, (nama, pins) in PIN.items():
            for n, pin in enumerate(pins, 1):
                sumber, susun, jt, papan, tajuk, huraian, alt = pin[:7]
                if sumber.startswith("3d:"):
                    t = sumber[3:]
                    q = Q[t]
                    kotak = [min(p[0] for p in q) / 2000, min(p[1] for p in q) / 2000, max(p[0] for p in q) / 2000, max(p[1] for p in q) / 2000]
                    im = Image.open(f"{d3}/{nama}__{t}.jpg").convert("RGB")
                else:
                    kotak, im = pin[7], Image.open(f"{galeri}/{sumber}").convert("RGB")
                ih = H if susun == "penuh" else H - JALUR
                c, luas = potong(im, kotak, W, ih, ISI.get(sumber, .82))
                nm = f"p{pid}-pin-{n}"
                c.save(f"{kerja}/src/{nm}.png")
                keluar = f"{kerja}/out/{nm}.jpg"
                if susun == "penuh":
                    c.save(keluar, quality=92, optimize=True)
                else:
                    bg, ink, sub = WARNA[k % 3]
                    k += 1
                    jalur = (f'<div class="b"><div class="t">{html.escape(jt)}</div>'
                             f'<div class="f">Printed poster or digital download</div><div class="w">wallmotto.com</div></div>')
                    for ts in (104, 96, 88, 80, 72):
                        open(f"{kerja}/_t.html", "w").write(TPL.format(W=W, H=H, ih=ih, dir="column" if susun == "bawah" else "column-reverse",
                                                                      bg=bg, ink=ink, sub=sub, ts=ts, img=f"src/{nm}.png", jalur=jalur))
                        pg.goto(f"file://{kerja}/_t.html")
                        pg.evaluate("document.fonts.ready")
                        ok = pg.evaluate("""() => [...document.querySelectorAll('.t,.f')].every(e => e.scrollWidth <= e.clientWidth)
                            && document.querySelector('.b').scrollHeight <= document.querySelector('.b').clientHeight
                            && document.fonts.check('600 20px Jost') && document.fonts.check('500 20px Inst')""")
                        if ok:
                            break
                    if not ok:
                        salah.append(f"{nm}: teks jalur melimpah")
                    pg.screenshot(path=f"{kerja}/_t.png")
                    Image.open(f"{kerja}/_t.png").convert("RGB").save(keluar, quality=92, optimize=True)
                huraian = f"{huraian} {F[n - 1]}"
                if jt:
                    alt = f"{alt} Text on the image: {jt}. Printed poster or digital download. wallmotto.com"
                if len(tajuk) > 100 or len(huraian) > 800 or len(alt) > 500:
                    salah.append(f"{nm}: melebihi had aksara")
                if LARANG.search(" ".join((tajuk, huraian, alt, jt))):
                    salah.append(f"{nm}: sebut format yang tidak dijual")
                rekod.append(dict(pid=pid, n=n, fail=f"{nm}.jpg", sumber=sumber, susun=susun, jalur=jt, luas_poster=round(luas, 2),
                                  board=papan, board_id=BOARD[papan], title=tajuk, description=huraian, alt_text=alt,
                                  hash=hashlib.sha256(open(keluar, "rb").read()).hexdigest()))
        br.close()
    for f in ("title", "description", "alt_text", "hash"):
        if len({r[f] for r in rekod}) != len(rekod):
            salah.append(f"{f} berulang")
    awal = {}
    for r in rekod:
        awal.setdefault(r["title"][:20].lower(), []).append(r["fail"])
    salah += [f"20 aksara pertama tajuk sama: {v}" for v in awal.values() if len(v) > 1]
    for r in rekod:
        if Image.open(f"{kerja}/out/{r['fail']}").size != (W, H):
            salah.append(f"{r['fail']}: saiz bukan {W}x{H}")
    json.dump(rekod, open(f"{kerja}/out/pin.json", "w"), indent=1, ensure_ascii=False)
    print(len(rekod), "pin; luas poster", min(r["luas_poster"] for r in rekod), "-", max(r["luas_poster"] for r in rekod), "; salah:", salah or "tiada")
    return not salah


if __name__ == "__main__":
    sys.exit(0 if main(*[os.path.abspath(a) for a in sys.argv[1:5]]) else 1)
