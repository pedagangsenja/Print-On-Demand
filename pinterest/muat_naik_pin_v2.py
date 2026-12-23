#!/usr/bin/env python3
"""Muat naik set pin v2 ke media WP (dilampir pada produk, di luar galeri), tetapkan gambar butang Save (meta f11_pin_image)
dan tulis giliran.json untuk plugin. Selamat diulang: fail dengan slug sama tidak dimuat naik semula.
Guna: python3 muat_naik_pin_v2.py <folder pin> [--padam-lama]   (perlu WP_URL, WP_USER, WP_APP_PASSWORD)
--padam-lama: padam media set v1 (<slug>-wall-art-pin-<n>.jpg, tertulis "Framed print") selepas set v2 lengkap."""
import json, os, sys
import requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pin_data import SLUG

D = sys.argv[1]
API = os.environ["WP_URL"].rstrip("/") + "/wp-json"
S = requests.Session()
S.auth = (os.environ["WP_USER"], os.environ["WP_APP_PASSWORD"])


def panggil(kaedah, laluan, **k):
    r = S.request(kaedah, API + laluan, timeout=120, **k)
    if not r.ok:
        sys.exit(f"gagal {kaedah} {laluan}: {r.status_code} {r.text[:200]}")
    return r.json()


def media(slug):
    a = panggil("GET", "/wp/v2/media", params={"slug": slug, "_fields": "id,slug,source_url,post"})
    return a[0] if a else None


rekod = json.load(open(f"{D}/pin.json"))
produk = {}
for pid, slug in SLUG.items():
    p = panggil("GET", "/wc/v3/products", params={"slug": slug, "_fields": "id,name,permalink"})
    if not p:
        sys.exit(f"produk {slug} tiada")
    produk[pid] = p[0]
per = {}
for r in rekod:
    p, slug = produk[r["pid"]], SLUG[r["pid"]]
    nama = f"{slug}-poster-v2-pin-{r['n']}"
    m = media(nama)
    if not m:
        m = panggil("POST", "/wp/v2/media", data=open(f"{D}/{r['fail']}", "rb").read(),
                    headers={"Content-Type": "image/jpeg", "Content-Disposition": f'attachment; filename="{nama}.jpg"'})
        panggil("POST", f"/wp/v2/media/{m['id']}", json={"post": p["id"], "alt_text": r["alt_text"], "title": r["title"]})
    if r["n"] == 1:
        panggil("PUT", f"/wc/v3/products/{p['id']}", json={"meta_data": [{"key": "f11_pin_image", "value": str(m["id"])}]})
    per.setdefault(r["pid"], []).append({
        "board_id": r["board_id"], "title": r["title"], "description": r["description"],
        "link": f"{p['permalink']}?utm_source=pinterest&utm_medium=social&utm_campaign=autopost&utm_content=p{p['id']}-v2-{r['n']}",
        "alt_text": r["alt_text"], "image_url": m["source_url"], "pid": p["id"], "media_id": m["id"], "ai": True})
    print(m["id"], nama)
giliran = [per[pid][i] for i in range(3) for pid in per]  # produk bergilir; pin kedua produk sama selepas 8 pin
json.dump(giliran, open(f"{D}/giliran.json", "w"), indent=1, ensure_ascii=False)
print(len(giliran), "item ->", f"{D}/giliran.json")
if "--padam-lama" in sys.argv:
    for slug in SLUG.values():
        for n in (1, 2, 3):
            m = media(f"{slug}-wall-art-pin-{n}")
            if m:
                panggil("DELETE", f"/wp/v2/media/{m['id']}", params={"force": "true"})
                print("padam", m["id"], m["slug"])
