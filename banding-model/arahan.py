"""Arahan (teks sahaja) untuk jana lettering. Setiap model menerima arahan yang sama tepat.

Ayat baharu = satu baris dalam senarai.txt: kod | gaya | baris / baris / baris. 10 gaya = 10 gambar contoh lettering tangan (R1-R10).
Kod boleh diikuti benih: "A01@7" = ayat A01 dengan benih 7 (cubaan lain bagi ayat yang sama); tanpa @ = benih 42.
Huruf putih rata tanpa tekstur supaya boleh ditukar ke vektor; bintik / kain ditambah kemudian pada saiz cetak.
Huruf memenuhi bingkai: tepi kosong ditambah kemudian semasa disusun atas poster, jadi tiada piksel dibazirkan.
"""
import os

AWAL = "Create a hand-lettered quote artwork. {warna} "
AKHIR = " The lettering block is large and fills most of the frame, with a small even margin on every side. Every letter is drawn by hand by a professional lettering artist, not a font. Exact spelling, no additional words, no symbols, no border, no signature."
PUTIH = "Flat pure white lettering on a solid black background, no texture, crisp vector edges."
BILANGAN = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven"}
TEGAK, LEBAR = (640, 960), (960, 640)
# gaya: (warna, saiz kanvas, huraian)
GAYA = {
    "berus-kering": ("Black ink lettering on a plain white background.", TEGAK, "Style: bold expressive brush-pen script. Strongly slanted lowercase letters drawn with a loaded round brush, thick downstrokes, quick tapered exit strokes with dry split bristle ends. Strong size contrast between lines: the words {besar} are huge, the other lines are small quick brush handwriting tucked between them. The whole block climbs to the right, with one fast tapered brush underline below the last line."),
    "berus-tebal": (PUTIH, TEGAK, "Style: heavy tall condensed slanted brush-pen script with thick downstrokes and needle-thin hairlines, lines stacked so tightly that the strokes interlock, long thick brush swashes with split dry-bristle tips growing out of the capitals and crossbars, extra hairline loops that echo the letter outlines, and small round ink splatter dots around the edges."),
    "potong-tebal": (PUTIH, TEGAK, "Style: chunky cut-brush capital letters. Very thick uneven strokes whose ends break into two or three blunt bristle fingers, rounded ink corners, letters of different heights wedged into each other, the block climbing to the right, and short white speed marks and flecks scattered around the letters."),
    "logo-marker": (PUTIH, LEBAR, "Style: fast brush-marker logotype script. Strongly slanted, high contrast, pointed blade-like terminals, the block climbing to the right, a separate tapered bar stroke above and another below that lock the lines into one compact badge shape."),
    "papan-tanda": (PUTIH, LEBAR, "Style: sign-painter script. Strongly slanted letters with high contrast between thick downstrokes and thin joins, sharp flat pen terminals, and long ribbon flourishes that grow out of the first capital, the last letter and the descenders, each flourish swelling thick in the middle and tapering to a point at both ends, wrapping above, between and below the lines."),
    "logo-berat": ("Flat cream lettering on a solid charcoal black background, no texture, crisp vector edges.", LEBAR, "Style: very heavy logotype script. Thick letters fused together where they touch, small sharp teardrop counters, chisel-cut flat terminals with crisp corners, the whole block climbing to the right, a giant first capital that curls far to the left, and one arched heavy swoosh under each line that grows out of a letter."),
    "marker-bersudut": (PUTIH, TEGAK, "Style: huge heavy angular hand-cut marker capitals. Slanted strokes with blunt chipped diagonal ends, uneven letter heights that lock into each other like puzzle pieces with very small gaps, the whole block climbing steeply to the right."),
    "skrip-bulat": (PUTIH, TEGAK, "Style: brush-script hand lettering. Slightly right-leaning letters, thick downstrokes and thinner upstrokes with rounded brush ends, tall narrow lowercase, small loops, a long sweeping entry stroke on each capital, the crossbar of the letter t drawn as one long tapering swash, one tapered horizontal stroke under the last line, the lines tightly interlocked with even black gaps so the block reads as one compact shape."),
    "satu-garis": (PUTIH, TEGAK, "Style: rounded monoline script. Every stroke has exactly the same thickness with round ends, letters joined in one continuous line, slanted to the right, big open looping flourishes that grow out of the capitals and the last letters and cross over themselves, the block climbing to the right, lines nested tightly together, a looping ribbon knot below the last line, and one small solid heart. Every flourish stays attached to a letter, no loose floating strokes."),
    "ikal-padat": (PUTIH, TEGAK, "Style: heavy rounded interlocking retro script. Thick bulbous letters with ball terminals, big curled swashes that roll into circles, lines packed so tightly that the curls of one line fill the gaps of the next, thin black gaps where one stroke passes over another, flat with no shading, the whole block forming one dense rounded shape that climbs to the right."),
}
AYAT = {
    "R1": ("berus-kering", ["Dare", "to try", "again when", "it feels", "Hard", "today"]),
    "R2": ("berus-tebal", ["Quit", "waiting", "Begin", "moving"]),
    "R3": ("potong-tebal", ["DOUBT", "CAN'T", "WIN"]),
    "R4": ("logo-marker", ["Fresh", "Start"]),
    "R5": ("papan-tanda", ["Kindness", "is", "Courage"]),
    "R6": ("logo-berat", ["Pure", "Grit"]),
    "R7": ("marker-bersudut", ["GRIT", "WINS THE", "RACE!"]),
    "R8": ("skrip-bulat", ["Take", "Brave", "Steps"]),
    "R9": ("satu-garis", ["Love", "Grows", "in small", "Moments"]),
    "R10": ("ikal-padat", ["The", "quieter", "You work", "The more", "You Build"]),
}
BESAR = {"R1": ["Dare", "Hard"]}
SENARAI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "senarai.txt")
if os.path.exists(SENARAI):
    with open(SENARAI, encoding="utf-8") as f:
        for b in f:
            if b.strip() and not b.startswith("#"):
                k, g, t = (x.strip() for x in b.split("|"))
                assert g in GAYA and k not in AYAT and "@" not in k and "," not in k, b
                AYAT[k] = (g, [x.strip() for x in t.split("/")])


def benih(kod):
    return int((kod.split("@") + ["42"])[1])


def saiz(kod):
    return GAYA[AYAT[kod.split("@")[0]][0]][1]


def arahan(kod):
    kod = kod.split("@")[0]
    gaya, baris = AYAT[kod]
    warna, _, huraian = GAYA[gaya]
    ayat = ", ".join(f'"{b}"' for b in baris)
    besar = " and ".join(f'"{b}"' for b in BESAR.get(kod, [baris[0], baris[-1]]))
    return f"{AWAL.format(warna=warna)}The text is {BILANGAN[len(baris)]} stacked lines reading exactly {ayat}. {huraian.replace('{besar}', besar)}{AKHIR}"
