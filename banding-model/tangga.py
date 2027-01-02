"""Arahan FLUX 3 untuk skrip berus condong bertangga: satu perkataan satu baris, setiap perkataan mendaki ~20 darjah.

Gaya contoh: gambar Azim 26 Dis 2026 ("cool people work here"); gambar itu diukur sahaja, tidak diberi kepada model.
Isi yang sama ditulis dalam empat panjang supaya kesan panjang arahan boleh dibanding pada benih yang sama.
Kod "cool-*" memakai perkataan gambar contoh, untuk banding sahaja (bukan untuk dijual).
"""
import json
import math

BARIS = {"cool": ["cool", "people", "work", "here"], "rehat": ["brave", "people", "rest", "too"]}
# ayat sendiri untuk arahan pilihan sahaja (kotak); kedudukan dikira oleh susun()
AYAT_KOTAK = {"idea": ["brave", "ideas", "live", "here"], "mula": ["begin", "messy", "anyway"], "menang": ["quiet", "wins", "still", "count"],
              "cahaya": ["keep", "your", "spark", "lit"]}
# kotak setiap perkataan atas kertas 2:3, grid 0-1000 [atas, kiri, bawah, kanan]; "cool" diukur daripada gambar contoh
KOTAK = {
    "cool": [[143, 193, 373, 615], [291, 137, 629, 819], [434, 310, 687, 819], [657, 410, 833, 879]],
    "rehat": [[130, 160, 340, 725], [285, 137, 625, 819], [460, 350, 690, 800], [675, 500, 845, 870]],
}
HURUF = {"l": "the l is a slim open loop", "p": "the p has a long straight stem that drops far below its baseline", "t": "the t is a tall straight stem with one short rising crossbar",
         "q": "the q has a long straight stem that drops far below its baseline", "g": "the g has a long narrow open loop below its baseline", "y": "the y has a long straight tail that drops far below its baseline"}
TINGGI = "bdhk"
BILANGAN = ["Two", "Three", "Four", "Five", "Six"]
KE = ["first", "second", "third", "fourth", "fifth", "sixth"]
# ukuran gambar contoh, unit = lebar kertas: lebar satu huruf, tinggi huruf kecil, tinggi l / h / k, ekor p / y, jarak baris, anjakan tengah setiap baris
LEBAR = {"i": .45, "j": .5, "l": .6, "t": .75, "f": .75, "r": .85, "w": 1.35, "m": 1.5}
NAIK, SATU, KECIL, ATAS, BAWAH, JARAK, GESER = math.tan(math.radians(19.5)), .121, .114, .25, .13, .24, .08


def susun(baris, tinggi=1.5, muat=(.76, 1.06)):
    """Kotak setiap perkataan [atas, kiri, bawah, kanan], grid 0-1000 atas kertas 2:3, blok di tengah; dikecilkan jika terlalu besar."""
    kotak = []
    for i, b in enumerate(baris):
        w = [SATU * LEBAR.get(c, 1) for c in b]
        kiri = u = i * GESER - sum(w) / 2
        atas, bawah = [], []
        for c, l in zip(b, w):
            dasar = i * JARAK - NAIK * (u + l / 2)
            atas.append(dasar - (ATAS if c in "bdfhklt" else KECIL))
            bawah.append(dasar + (BAWAH if c in "gjpqy" else 0))
            u += l
        kotak.append((min(atas), kiri, max(bawah), u))
    y0, x0, y1, x1 = min(k[0] for k in kotak), min(k[1] for k in kotak), max(k[2] for k in kotak), max(k[3] for k in kotak)
    s = min(1, muat[0] / (x1 - x0), muat[1] / (y1 - y0))
    return [[round((.5 + (v - m) * s / t) * 1000) for v, m, t in zip(k, ((y0 + y1) / 2, (x0 + x1) / 2) * 2, (tinggi, 1) * 2)] for k in kotak]


def _huruf(perkataan):
    """Bentuk huruf yang ada dalam perkataan sahaja. Elak "leg", "feet", "hand", "staircase": FLUX 3 pernah melukis bendanya."""
    ada = [f"the {x}" for x in TINGGI if x in perkataan]
    batang = [" and ".join(ada) + (" have tall straight stems" if len(ada) > 1 else " has a tall straight stem")] if ada else []
    return ", ".join([h for x, h in HURUF.items() if x in perkataan] + batang)


def pendek(a):
    return f'Black brush script lettering on white paper that says "{" ".join(BARIS[a])}", one word per line, slanted upward.'


def sederhana(a):
    teks = "\n".join(BARIS[a])
    return (f'Hand-lettered quote print, black brush-pen ink on plain white paper, seen straight on. Casual lowercase brush handwriting reads, one word on each line, "{teks}". '
            "Every word climbs steeply from lower left to upper right at about twenty degrees, and each line starts a little further to the right than the line above. "
            "Narrow letters, medium-thick strokes of nearly even thickness, blunt slightly ragged stroke ends, a quick upward flick on the last letter. Wide empty white margins on all sides.")


def panjang(a):
    b = BARIS[a]
    teks = "\n".join(b)
    return ("Black-and-white hand-lettered typographic print, black ink drawn with a worn round brush pen on smooth white paper, scanned flat and seen straight on. "
            "The background is one even plain white field from edge to edge. "
            f'Casual lowercase brush handwriting reads, in four lines with one word on each line, "{teks}". '
            "Each word is written on its own steep baseline that climbs from lower left to upper right at about twenty degrees, so its last letter sits much higher on the page than its first letter, "
            "and all four baselines run parallel. "
            f'The block steps diagonally down the page: "{b[0]}" sits at the upper left of center, "{b[1]}" below it is the widest and starts furthest to the left, "{b[2]}" starts near the center, '
            f'and "{b[3]}" sits lowest and ends furthest to the right. Tall letters reach up into the open space under the line above. '
            f"The letters are narrow leaning ovals and long straight stems, lightly joined, all drawn with one medium-thick stroke of nearly even thickness: {_huruf(''.join(b))}, "
            "and the last letter of every word ends in a curved stroke that sweeps up to a thin point. "
            "Stroke edges are slightly ragged, and the lower ends of the stems are blunt with two or three frayed bristle marks. Every stroke is solid opaque black. "
            "The lettering covers about three quarters of the page, with wide empty white margins on all sides.")


def _tempat(i, letak):
    kiri = [k[1] for k in letak]
    if i in (0, len(letak) - 1):
        return "lowest and furthest to the right" if i else "at the upper left of center"
    if kiri[i] == min(kiri):
        return "below it that starts furthest to the left"
    return "that starts near the center" if 290 <= kiri[i] <= 450 else "below it a little further to the right"


def kotak(a):
    """Panjang + kedudukan setiap perkataan (format kotak rasmi FLUX 3: <id> dalam ayat, senarai JSON di hujung)."""
    b = BARIS.get(a) or AYAT_KOTAK[a]
    letak = KOTAK.get(a) or susun(b)
    perkataan = [f"a {'longer ' if i == 1 and len(x) > len(b[0]) else ''}{KE[i]} word <En_Text_{i + 1}> {_tempat(i, letak)}" for i, x in enumerate(b)]
    bil = BILANGAN[len(b) - 2]
    kapsyen = ("Black-and-white hand-lettered typographic print, black brush-pen ink on smooth plain white paper <paper_1>, scanned flat and seen straight on. "
               f"{bil} words of casual lowercase brush handwriting step diagonally down the page: {', '.join(perkataan[:-1])}, and {perkataan[-1]}. "
               "Every word climbs from lower left to upper right at about twenty degrees on parallel baselines, and tall letters reach up into the open space under the line above. "
               f"All {bil.lower()} words share the same letter height, the same medium-thick stroke of nearly even thickness and the same solid black ink. Wide empty white margins surround the lettering.")
    jadual = [{"id": "paper_1", "bbox": [0, 0, 1000, 1000], "desc": "A smooth sheet of plain white paper, one even white field from edge to edge."}]
    for i, (x, k) in enumerate(zip(b, letak), 1):
        watak = _huruf(x)
        jadual.append({"id": f"En_Text_{i}", "bbox": k, "desc": f'The word "{x}" in black lowercase brush handwriting, climbing steeply to the right. Narrow leaning letters, slightly ragged stroke edges, blunt frayed stroke ends'
                       + (f"; {watak}" if watak else "") + ("." if x[-1] in "gjqy" else "; the last letter sweeps up to a thin point.")})
    return f"{kapsyen} {json.dumps(jadual)}"


# arahan pendek di atas selepas dipanjangkan oleh penulis arahan rasmi FLUX 3 (flux-3-image-klein-pup, Q8, tetapan rasmi, 26 Dis 2026).
# Penulis itu menukar susunan "rehat" kepada tiga baris walaupun diminta satu perkataan satu baris.
RASMI = {
    "cool": "Minimalist calligraphic artwork on a tall sheet of white paper, viewed straight-on with even, shadowless lighting. Centered across the page is black brush-script lettering reading \"cool\\npeople\\nwork\\nhere\", with one word on each line. The four lines rise diagonally from lower left to upper right, forming an upward slant while remaining evenly spaced and centered within the composition. Each word uses large, fluid hand-painted cursive strokes with tapered ends, visible bristle texture, varied ink density, and sweeping flourishes contained close to the letterforms. Generous blank white space surrounds the text above and below.",
    "rehat": "Minimalist calligraphic artwork on a tall sheet of white paper, viewed straight-on with even, shadowless lighting. Centered across the page is black brush-script lettering reading \"brave\\npeople\\nrest too\", with one word on each line. The three lines rise diagonally from lower left to upper right, forming an upward slant while remaining centered within the composition. Each phrase uses large, fluid hand-painted letters with broad black strokes, tapered ends, visible bristle texture, and long sweeping calligraphic flourishes. Generous blank white space surrounds the lettering, with no borders, illustrations, or additional text.",
}


def rasmi(a):
    return RASMI[a]


TANGGA = {f"{a}-{f.__name__}": f(a) for a in BARIS for f in (pendek, sederhana, panjang, kotak, rasmi)}
TANGGA.update({f"{a}-kotak": kotak(a) for a in AYAT_KOTAK})

if __name__ == "__main__":
    for k, t in TANGGA.items():
        print(f"## {k}: {len(t.split())} patah\n{t}\n")
