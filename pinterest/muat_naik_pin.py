#!/usr/bin/env python3
"""Muat naik gambar pin 2:3 ke media WP (dilampir pada produk, DI LUAR galeri) dan tulis giliran.json.
Guna: python3 muat_naik_pin.py <folder pin-imej>   (perlu WP_URL, WP_USER, WP_APP_PASSWORD)
Selamat diulang: fail yang sudah ada (slug sama) tidak dimuat naik semula."""
import html, json, os, re, sys
import requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bina_giliran import P, BOARD, UTM, VIEW, SITE, bersih

D = sys.argv[1]
WP = os.environ["WP_URL"].rstrip("/") + "/wp-json/wp/v2"
A = (os.environ["WP_USER"], os.environ["WP_APP_PASSWORD"])
rekod = json.load(open(f"{D}/pin.json"))
prods = {p["id"]: p for p in requests.get(f"{SITE}/wp-json/wc/store/v1/products?per_page=50", timeout=30).json()}
per = {}
for r in rekod:
    p = prods[r["pid"]]
    slug = p["permalink"].rstrip("/").split("/")[-1]
    nama = f"{slug}-wall-art-pin-{r['n']}"
    src_alt = next(bersih(i["alt"]) for i in p["images"] if i["src"] == r["sumber"])
    pname = html.unescape(p["name"])
    alt = f"{src_alt}. Text on the image: {pname}, framed print, poster or printable download, wallmotto.com"
    ada = requests.get(f"{WP}/media", params={"slug": nama, "_fields": "id,source_url"}, auth=A, timeout=30).json()
    if ada:
        m = ada[0]
    else:
        m = requests.post(f"{WP}/media", auth=A, timeout=120, data=open(f"{D}/{r['fail']}", "rb").read(),
                          headers={"Content-Type": "image/jpeg", "Content-Disposition": f'attachment; filename="{nama}.jpg"'}).json()
        if "id" not in m:
            sys.exit(f"gagal muat naik {nama}: {str(m)[:200]}")
        requests.post(f"{WP}/media/{m['id']}", auth=A, timeout=30,
                      json={"post": r["pid"], "alt_text": alt, "title": f"{pname} | Pinterest pin {r['n']}"}).raise_for_status()
    judul, gaya, kw = P[r["pid"]]
    cats = [c["name"] for c in p["categories"]]
    boards = [BOARD[c] for c in ("Motivation", "Office", "Gym") if c in cats] or [BOARD["Motivation"]]
    sd = bersih(p["short_description"]).split(" Digital download")[0]
    n = r["n"]
    per.setdefault(r["pid"], []).append({
        "board_id": boards[(n - 1) % len(boards)],
        "title": f"{judul} | {r['kata'].title()} | {VIEW.get(n, 'Framed')} Print"[:100],
        "description": f"{sd} {r['kata'].capitalize()} idea: {gaya}. Available as a framed print, poster print or instant printable download in 5 sizes."[:800],
        "link": f"{p['permalink']}?{UTM.format(c=f'p{r['pid']}-m{n}')}",
        "alt_text": alt[:500], "image_url": m["source_url"], "pid": r["pid"], "media_id": m["id"], "ai": True,
    })
    print(m["id"], m["source_url"])
out = []
while any(per.values()):
    for pid in sorted(per):
        if per[pid]:
            out.append(per[pid].pop(0))
json.dump(out, open(f"{D}/giliran.json", "w"), indent=1, ensure_ascii=False)
print(len(out), "item ->", f"{D}/giliran.json")
