"""Tukar ayat pada poster lettering siap, gaya huruf kekal: poster asal = gambar rujukan, setiap baris = satu kotak (FLUX 3 Klein, 8 langkah).

senarai-tukar.txt: kod | poster asal | baris / baris / baris     (bilangan baris mesti sama dengan poster asal)
Poster asal = rujukan/tukar/<nama>.png, design kita sendiri sahaja. Diuji 26 Dis 2026: 10/10 ejaan betul; LoRA FontBox tidak menambah mutu.
"""
import json
import os

# baris asal + kotaknya atas poster, grid 0-1000 [atas, kiri, bawah, kanan]
POSTER_ASAL = {"brave": [("Take", [130, 190, 385, 830]), ("Brave", [385, 140, 610, 905]), ("Steps", [575, 170, 830, 855])],
               # SD051B: poster asal dipilih ikut corak garis bawah (peraturan garis 2 Jan 2027)
               "steps": [("Small", [126, 181, 384, 846]), ("Steps", [375, 148, 605, 865]), ("Matter", [586, 158, 833, 875])],
               "hope": [("Hope", [137, 203, 384, 816]), ("Takes", [362, 158, 615, 832]), ("Practice", [583, 115, 833, 900])],
               "begin": [("Begin", [137, 166, 397, 830]), ("Before", [378, 137, 618, 904]), ("Ready", [553, 178, 833, 865])],
               "beginx": [("Begin", [137, 166, 397, 830]), ("Before", [378, 137, 618, 904]), ("Ready", [553, 178, 833, 865])]}
# huruf besar yang pernah terikut coretan huruf asal (26 Dis: "Every" jadi "Bvery", L dan H dapat palang atas): bentuknya dinyatakan
HURUF = {"E": "has three separate horizontal arms and stays open on its right side", "L": "is one tall plain stem and one foot stroke, with nothing at its top",
         "K": "is one tall plain stem with two diagonal strokes meeting at its middle, wide open at the top right, and it is not an R",
         "Y": "is a classic capital Y: two straight arms of equal height that meet in a V at mid height, standing on one straight stem, with no hook, no curl and no flat bar",
         "H": "is two tall plain stems joined by one crossbar, with nothing at its top"}
AYAT_TUKAR = {}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "senarai-tukar.txt"), encoding="utf-8") as f:
    for b in f:
        if b.strip() and not b.startswith("#"):
            k, asal, t = (x.strip() for x in b.split("|"))
            baris = [x.strip() for x in t.split("/")]
            assert k not in AYAT_TUKAR and len(baris) == len(POSTER_ASAL[asal]), b
            AYAT_TUKAR[k] = (asal, baris)


def _kotak(lama, baru, k):
    """Perkataan lebih panjang daripada baris asal diberi kotak lebih lebar supaya hurufnya tidak dihimpit."""
    tambah = min(max(len(baru) - len(lama), 0) * 35, 90)
    return [k[0], max(k[1] - tambah // 2, 60), k[2], min(k[3] + tambah // 2, 940)]


def tukar(kod):
    asal, baris = AYAT_TUKAR[kod.split("@")[0]]
    ayat, kotak = "", []
    for i, ((lama, k), baru) in enumerate(zip(POSTER_ASAL[asal], baris), 2):
        ayat += (f'In `<ref_image_0>`, change the text "{lama}" `<obj_{i}>` to "{baru}" and center align it, and maintain the exact font typographic style, '
                 "character spacing, colors, and style. ")
        kotak.append({"id": f"obj_{i}", "from": None, "src_bbox": None, "tgt_bbox": _kotak(lama, baru, k), "desc": baru})
        if baru[0] in HURUF and (i > 2 or baru[0] == "Y"):  # baris pertama hanya gagal pada Y (You Kept Going, 2 Jan 2027)
            ayat += f'The capital {baru[0]} of "{baru}" {HURUF[baru[0]]}. '
    if kod.startswith("T0"):  # SD051B pusingan 3: huruf nipis / renggang ditolak Azim
        ayat += ("Every word keeps the same heavy, wide brush strokes as the original lettering, with letters packed close together and all three words almost equally wide. "
                 "There is no underline under the first word or the second word, only under the last word. ")
    kotak.append({"id": "obj_1", "from": "ref_image_0", "src_bbox": [0, 0, 1000, 1000], "tgt_bbox": [0, 0, 1000, 1000], "desc": "backdrop"})
    return (ayat + "Keep the rest of the image completely unchanged, preserving the backdrop, art, and all other text `<obj_1>`. "
            + json.dumps(kotak, separators=(",", ":"), ensure_ascii=False))
