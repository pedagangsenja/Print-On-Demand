#!/usr/bin/env python3
"""Jana gambar pin 2:3 (1000x1500) dari mockup "framed" produk hidup wallmotto.com.
Mockup persegi dipapar PENUH (tiada potongan); jalur teks 500 px: kata kunci, nama produk, format, wallmotto.com.
Font jenama laman (Jost 600 + Instrument Sans, OFL). Keluaran: <out>/p<id>-pin-<n>.jpg + pin.json.
Guna: python3 bina_pin_imej.py <folder kerja>   (perlu fonts/*.woff2 dalam folder kerja)"""
import html, json, os, re, sys, asyncio
import requests
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bina_giliran import P, SITE

W, H = 1000, 1500
TPL = """<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:Jost;font-weight:600;src:url(fonts/jost-latin.woff2)}}
@font-face{{font-family:Inst;font-weight:400 700;src:url(fonts/instrument-sans-latin.woff2)}}
*{{margin:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;display:flex;flex-direction:{dir};background:{bg};color:{ink};overflow:hidden}}
img{{width:1000px;height:1000px;display:block;flex:none}}
.b{{flex:1;min-height:0;padding:46px 60px 42px;display:flex;flex-direction:column}}
.k{{font:600 31px/1.2 Inst;letter-spacing:.13em;text-transform:uppercase;color:{acc}}}
.t{{font:600 {ts}px/1.02 Jost;letter-spacing:-.015em;margin-top:16px;text-wrap:balance}}
.f{{font:400 33px/1.3 Inst;color:{sub};margin-top:20px}}
.w{{font:600 33px/1 Jost;margin-top:auto;letter-spacing:.01em}}
</style><body><img src="{img}"><div class="b"><div class="k">{k}</div><div class="t">{t}</div><div class="f">Framed print &nbsp;·&nbsp; Poster &nbsp;·&nbsp; Printable download</div><div class="w">wallmotto.com</div></div>"""
GAYA = [  # bergilir: jalur cerah bawah, jalur gelap bawah, jalur cerah atas
    dict(dir="column", bg="#F3F4F1", ink="#17201C", acc="#0A7D52", sub="#57605B"),
    dict(dir="column", bg="#17201C", ink="#FFFFFF", acc="#9FD8BF", sub="#C9CFCB"),
    dict(dir="column-reverse", bg="#F3F4F1", ink="#17201C", acc="#0A7D52", sub="#57605B"),
]


async def main(kerja):
    from playwright.async_api import async_playwright
    os.makedirs(f"{kerja}/src", exist_ok=True); os.makedirs(f"{kerja}/out", exist_ok=True)
    prods = requests.get(f"{SITE}/wp-json/wc/store/v1/products?per_page=50", timeout=30).json()
    rekod = []
    async with async_playwright() as pw:
        br = await pw.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
        pg = await br.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for p in sorted(prods, key=lambda x: x["id"]):
            if p["id"] not in P:
                print("LANGKAU (tiada dalam P):", p["id"], p["name"]); continue
            nama = html.unescape(p["name"])
            kw = P[p["id"]][2]
            imgs = [i for i in p["images"] if re.search(r"-framed(-\d+)?\.webp$", i["src"])]
            for n, im in enumerate(imgs, 1):
                src = f"src/{os.path.basename(im['src'])}"
                if not os.path.exists(f"{kerja}/{src}"):
                    open(f"{kerja}/{src}", "wb").write(requests.get(im["src"], timeout=60).content)
                g = GAYA[(n - 1) % len(GAYA)]
                for ts in (104, 92, 80, 70, 60):  # font tajuk terbesar yang muat dalam jalur
                    open(f"{kerja}/_t.html", "w").write(TPL.format(W=W, H=H, img=src, k=html.escape(kw[(n - 1) % len(kw)]),
                                                                     t=html.escape(nama), ts=ts, **g))
                    await pg.goto(f"file://{kerja}/_t.html"); await pg.evaluate("document.fonts.ready")
                    # QC susun atur: teks tidak melimpah jalur, font jenama dimuat, mockup penuh
                    ok = await pg.evaluate("""() => {const b=document.querySelector('.b'), w=document.querySelector('.w').getBoundingClientRect(), f=document.querySelector('.f').getBoundingClientRect(), k=document.querySelector('.k');
                        return {limpah: b.scrollHeight>b.clientHeight+1 || w.top < f.bottom+22 || k.scrollWidth>k.clientWidth+1 || document.body.scrollHeight>1500, font: document.fonts.check('600 20px Jost') && document.fonts.check('400 20px Inst'),
                                img: document.querySelector('img').naturalWidth}}""")
                    if not ok["limpah"]:
                        break
                ok["ts"] = ts
                nm = f"p{p['id']}-pin-{n}"
                await pg.screenshot(path=f"{kerja}/out/{nm}.png")
                Image.open(f"{kerja}/out/{nm}.png").convert("RGB").save(f"{kerja}/out/{nm}.jpg", quality=90, optimize=True)
                os.remove(f"{kerja}/out/{nm}.png")
                rekod.append(dict(pid=p["id"], n=n, fail=f"{nm}.jpg", sumber=im["src"], kata=kw[(n - 1) % len(kw)], gaya=(n - 1) % 3, **ok))
        await br.close()
    json.dump(rekod, open(f"{kerja}/out/pin.json", "w"), indent=1)
    gagal = [r for r in rekod if r["limpah"] or not r["font"] or r["img"] < 1000]
    print(len(rekod), "pin;", len(gagal), "gagal QC susun atur", [r["fail"] for r in gagal])

if __name__ == "__main__":
    asyncio.run(main(os.path.abspath(sys.argv[1])))
