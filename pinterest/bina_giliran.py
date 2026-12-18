#!/usr/bin/env python3
"""Bina baris gilir pin dari produk hidup wallmotto.com (Store API awam).
Imej = 7 mockup "framed" setiap produk (gambar laman = mockup lulus QC); tiada imej berulang.
Susunan: giliran produk (hari berturut-turut produk berbeza).
Guna:  python3 bina_giliran.py > giliran.json
       python3 bina_giliran.py --hantar   (POST ke /wp-json/wmpp/v1/queue, perlu WP_URL/WP_USER/WP_APP_PASSWORD)"""
import json, os, re, sys
import requests

SITE = "https://wallmotto.com"
BOARD = {"Motivation": "261560759547835708", "Office": "261560759547835763", "Gym": "261560759547835764"}
UTM = "utm_source=pinterest&utm_medium=social&utm_campaign=autopost&utm_content={c}"

# Kata kunci (memori pinterest-kata-kunci) + gaya ringkas setiap produk.
P = {
    175: ("Gym Motivation Poster", "bold manifesto typography", ["home gym wall art", "gym motivation quotes", "motivational wall art"]),
    154: ("Ambition Definition Print", "minimal black definition poster", ["home office wall art", "motivational quotes for office wall", "definition wall art"]),
    133: ("Start Where You Are Quote Poster", "bold black typography poster", ["motivational wall art", "home office motivation wall art", "typography wall art"]),
    112: ("Funny Office Wall Art", "dry office humor typography print", ["funny office wall art", "office humor poster", "coworker gift"]),
    91: ("Hope Quote Wall Art", "script and caps typography print", ["inspirational quote wall art", "bedroom quotes wall art", "reading nook decor"]),
    70: ("Courage Definition Print", "cream dictionary-style poster", ["definition wall art", "motivational quotes for office wall", "inspirational wall art"]),
    49: ("Do It for Future You Poster", "bold motivational typography", ["gym motivation quotes", "study motivation poster", "motivational wall art"]),
    28: ("It's Not Luck Motivational Poster", "minimal black typography poster", ["home gym wall art", "motivational quotes for office wall", "typography wall art"]),
}
VIEW = {1: "Framed", 2: "Close-Up", 3: "Detail", 4: "Framed Close View", 5: "In a Room", 6: "Living Space", 7: "Wall Decor Idea"}


def bersih(s):
    return re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", s)).replace("&#8217;", "'").strip()


def bina():
    prods = requests.get(f"{SITE}/wp-json/wc/store/v1/products?per_page=50", timeout=30).json()
    per = {}
    for p in prods:
        if p["id"] not in P:
            print(f"AMARAN: produk {p['id']} {p['name']} tiada dalam P, dilangkau", file=sys.stderr)
            continue
        judul, gaya, kw = P[p["id"]]
        cats = [c["name"] for c in p["categories"]]
        boards = [BOARD[c] for c in ("Motivation", "Office", "Gym") if c in cats] or [BOARD["Motivation"]]
        sd = bersih(p["short_description"]).split(" Digital download")[0]
        imgs = [i for i in p["images"] if re.search(r"-framed(-\d+)?\.webp$", i["src"])]
        items = []
        for n, im in enumerate(imgs, 1):
            k = kw[(n - 1) % len(kw)]
            title = f"{judul} | {k.title()} | {VIEW.get(n, 'Framed')} Print"[:100]
            desc = (f"{sd} {k.capitalize()} idea: {gaya}. "
                    f"Available as a framed print, poster print or instant printable download in 5 sizes.")[:800]
            items.append({
                "board_id": boards[(n - 1) % len(boards)],
                "title": title,
                "description": desc,
                "link": f"{p['permalink']}?{UTM.format(c=f'p{p['id']}-m{n}')}",
                "alt_text": bersih(im["alt"])[:500],
                "image_url": im["src"],
            })
        per[p["id"]] = items
    out, i = [], 0
    while any(per.values()):
        for pid in sorted(per):
            if per[pid]:
                out.append(per[pid].pop(0))
    return out


if __name__ == "__main__":
    items = bina()
    if "--hantar" in sys.argv:
        r = requests.post(f"{os.environ['WP_URL'].rstrip('/')}/wp-json/wmpp/v1/queue", json={"items": items},
                          auth=(os.environ["WP_USER"], os.environ["WP_APP_PASSWORD"]), timeout=60)
        print(r.status_code, r.text[:300])
    else:
        json.dump(items, sys.stdout, indent=1, ensure_ascii=False)
