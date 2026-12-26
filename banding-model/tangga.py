"""Arahan FLUX 3 untuk skrip berus condong bertangga: satu perkataan satu baris, setiap perkataan mendaki ~20 darjah.

Gaya contoh: gambar Azim 26 Dis 2026 ("cool people work here"); gambar itu diukur sahaja, tidak diberi kepada model.
Isi yang sama ditulis dalam empat panjang supaya kesan panjang arahan boleh dibanding pada benih yang sama.
Kod "cool-*" memakai perkataan gambar contoh, untuk banding sahaja (bukan untuk dijual).
"""
import json

BARIS = {"cool": ["cool", "people", "work", "here"], "rehat": ["brave", "people", "rest", "too"]}
# kotak setiap perkataan atas kertas 2:3, grid 0-1000 [atas, kiri, bawah, kanan]; "cool" diukur daripada gambar contoh
KOTAK = {
    "cool": [[143, 193, 373, 615], [291, 137, 629, 819], [434, 310, 687, 819], [657, 410, 833, 879]],
    "rehat": [[130, 160, 340, 725], [285, 137, 625, 819], [460, 350, 690, 800], [675, 500, 845, 870]],
}
HURUF = {"l": "the l is a slim open loop", "p": "the p has a long straight stem that drops far below its baseline", "t": "the t is a tall straight stem with one short rising crossbar"}
TINGGI = "bdhk"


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


def kotak(a):
    """Panjang + kedudukan setiap perkataan (format kotak rasmi FLUX 3: <id> dalam ayat, senarai JSON di hujung)."""
    b = BARIS[a]
    kapsyen = ("Black-and-white hand-lettered typographic print, black brush-pen ink on smooth plain white paper <paper_1>, scanned flat and seen straight on. "
               "Four words of casual lowercase brush handwriting step diagonally down the page: a first word <En_Text_1> at the upper left of center, a longer second word <En_Text_2> below it that starts "
               "furthest to the left, a third word <En_Text_3> that starts near the center, and a fourth word <En_Text_4> lowest and furthest to the right. "
               "Every word climbs from lower left to upper right at about twenty degrees on parallel baselines, and tall letters reach up into the open space under the line above. "
               "All four words share the same letter height, the same medium-thick stroke of nearly even thickness and the same solid black ink. Wide empty white margins surround the lettering.")
    jadual = [{"id": "paper_1", "bbox": [0, 0, 1000, 1000], "desc": "A smooth sheet of plain white paper, one even white field from edge to edge."}]
    for i, (x, k) in enumerate(zip(b, KOTAK[a]), 1):
        watak = _huruf(x)
        jadual.append({"id": f"En_Text_{i}", "bbox": k, "desc": f'The word "{x}" in black lowercase brush handwriting, climbing steeply to the right. Narrow leaning letters, slightly ragged stroke edges, blunt frayed stroke ends'
                       + (f"; {watak}" if watak else "") + "; the last letter sweeps up to a thin point."})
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

if __name__ == "__main__":
    for k, t in TANGGA.items():
        print(f"## {k}: {len(t.split())} patah\n{t}\n")
