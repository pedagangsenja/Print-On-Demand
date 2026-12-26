#!/usr/bin/env python3
"""Muat naik set pin v3 ke media WordPress, tukar gambar butang Save to Pinterest dan tukar giliran plugin Pin Publisher.
Selamat diulang: media dengan nama sama tidak dimuat naik semula. Skrip ini TIDAK PERNAH menerbitkan pin dan berhenti jika terbit automatik sedang ON.
Guna (perlu WP_USER, WP_APP_PASSWORD; WP_URL lalai https://wallmotto.com):
  python3 naik_pin_v3.py <folder pin> media     muat naik 24 gambar + tulis giliran.json (tiada perubahan pada laman)
  python3 naik_pin_v3.py <folder pin> pasang    gambar butang Save (meta f11_pin_image) + giliran: 24 item baharu masuk, item set lama keluar
  python3 naik_pin_v3.py <folder pin> isi       isi semula giliran daripada giliran.json (selepas tajuk, huraian atau alt dibetulkan)
  python3 naik_pin_v3.py <folder pin> undur     pulangkan gambar butang Save dan giliran daripada sandaran/"""
import hashlib, json, os, sys
import requests

D, KERJA = os.path.abspath(sys.argv[1]), sys.argv[2]
API = os.environ.get("WP_URL", "https://wallmotto.com").rstrip("/") + "/wp-json"
S = requests.Session()
S.auth = (os.environ["WP_USER"], os.environ["WP_APP_PASSWORD"])
S.headers["User-Agent"] = "wallmotto-tools"


def panggil(kaedah, laluan, **k):
    r = S.request(kaedah, API + laluan, timeout=120, **k)
    if not r.ok:
        sys.exit(f"gagal {kaedah} {laluan}: {r.status_code} {r.text[:200]}")
    return r.json()


def giliran():
    return panggil("GET", "/wmpp/v1/queue")["queue"]


def pastikan_off():
    s = panggil("GET", "/wmpp/v1/status")
    if s["enabled"] or s["approved"] or s["done"]:
        sys.exit(f"berhenti: auto {s['enabled']}, lulus {s['approved']}, sudah terbit {s['done']}; semak dahulu")


def produk(pid, slug):
    p = panggil("GET", f"/wc/v3/products/{pid}", params={"_fields": "id,slug,status,stock_status,permalink,meta_data"})
    if (p["slug"], p["status"], p["stock_status"]) != (slug, "publish", "instock"):
        sys.exit(f"produk {pid} bukan {slug} yang dijual")
    return p


def set_save(pid, mid):
    panggil("PUT", f"/wc/v3/products/{pid}", json={"meta_data": [{"key": "f11_pin_image", "value": str(mid)}]})
    panggil("POST", f"/wp/v2/product/{pid}", json={"status": "publish"})  # kosongkan cache LiteSpeed (ubahan /wc/v3 tidak)


def media():
    rekod = json.load(open(f"{D}/pin.json"))
    P = {r["pid"]: produk(r["pid"], r["slug"]) for r in rekod if r["n"] == 1}
    per = {}
    for r in rekod:
        nama = f"{r['slug']}-poster-v3-pin-{r['n']}"
        isi = open(f"{D}/{r['fail']}", "rb").read()
        a = panggil("GET", "/wp/v2/media", params={"slug": nama, "_fields": "id,source_url"})
        if a:
            m = a[0]
        else:
            m = panggil("POST", "/wp/v2/media", params={"post": r["pid"]}, data=isi, headers={"Content-Type": "image/jpeg", "Content-Disposition": f'attachment; filename="{nama}.jpg"'})
        panggil("POST", f"/wp/v2/media/{m['id']}", json={"post": r["pid"], "alt_text": r["alt_text"], "title": r["title"]})
        g = S.get(m["source_url"], timeout=60)
        if not (g.ok and g.headers["content-type"] == "image/jpeg" and g.content == isi):
            sys.exit(f"{nama}: fail di laman tidak sama dengan fail asal ({g.status_code})")
        r["hash"] = hashlib.sha256(g.content).hexdigest()  # selepas folder projek menambah maklumat asal gambar (C2PA); jangan dibuang
        per.setdefault(r["pid"], []).append({
            "board_id": r["board_id"], "title": r["title"], "description": r["description"],
            "link": f"{P[r['pid']]['permalink']}?utm_source=pinterest&utm_medium=social&utm_campaign=autopost&utm_content=p{r['pid']}-v3-{r['n']}",
            "alt_text": r["alt_text"], "image_url": m["source_url"], "pid": r["pid"], "media_id": m["id"], "ai": True})
        print(m["id"], nama, len(isi) // 1024, "KB")
    g = [per[pid][i] for i in range(3) for pid in per]  # produk bergilir: pin kedua produk sama selepas 8 pin (had 2 pin / URL / 7 hari)
    json.dump(g, open(f"{D}/giliran.json", "w"), indent=1, ensure_ascii=False)
    json.dump(rekod, open(f"{D}/pin.json", "w"), indent=1, ensure_ascii=False)
    print(len(g), "item ->", f"{D}/giliran.json")


def pasang():
    pastikan_off()
    g = json.load(open(f"{D}/giliran.json"))
    lama = [x for x in giliran() if "-v3-" not in x["link"]]
    if [x for x in giliran() if x.get("ok")]:
        sys.exit("berhenti: ada pin yang sudah diluluskan dalam giliran")
    print("tambah", panggil("POST", "/wmpp/v1/queue", json={"items": g}))
    kini = {x["image_url"] for x in giliran()}
    if not all(x["image_url"] in kini for x in g):
        sys.exit("berhenti: tidak semua pin baharu masuk giliran; item lama tidak dibuang")
    for x in lama:
        panggil("DELETE", "/wmpp/v1/queue", params={"qid": x["qid"]})
    for x in g[:8]:
        set_save(x["pid"], x["media_id"])
    q = giliran()
    print("giliran", len(q), "; baharu", sum("-v3-" in x["link"] for x in q), "; lulus", sum(bool(x.get("ok")) for x in q), "; tanda AI", sum(bool(x.get("ai")) for x in q))
    pastikan_off()


def isi():
    pastikan_off()
    g, kini = json.load(open(f"{D}/giliran.json")), giliran()
    if [x for x in kini if "-v3-" not in x["link"]]:
        sys.exit("berhenti: ada item lain dalam giliran")
    for x in g:
        panggil("POST", f"/wp/v2/media/{x['media_id']}", json={"alt_text": x["alt_text"], "title": x["title"]})
    for x in kini:
        panggil("DELETE", "/wmpp/v1/queue", params={"qid": x["qid"]})
    print("tambah", panggil("POST", "/wmpp/v1/queue", json={"items": g}))
    q = giliran()
    beza = [k for a, b in zip(g, q) for k in ("title", "description", "alt_text", "link", "image_url", "board_id") if a[k] != b[k]]
    print("giliran", len(q), "; tidak sama dengan giliran.json:", beza if beza or len(q) != len(g) else "tiada")
    pastikan_off()


def undur():
    pastikan_off()
    for pid, p in json.load(open(f"{D}/sandaran/produk-pin.json")).items():
        set_save(int(pid), p["f11_pin_image"][0])
    lama = json.load(open(f"{D}/sandaran/giliran-live.json"))["queue"]["queue"]
    baharu = giliran()
    print("tambah", panggil("POST", "/wmpp/v1/queue", json={"items": lama}))
    for x in baharu:
        if "-v3-" in x["link"]:
            panggil("DELETE", "/wmpp/v1/queue", params={"qid": x["qid"]})
    print("giliran", len(giliran()))
    pastikan_off()


{"media": media, "pasang": pasang, "isi": isi, "undur": undur}[KERJA]()
