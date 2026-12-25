"""Arahan (teks sahaja) untuk banding model. Setiap model menerima arahan yang sama tepat.

Ayat baharu = satu baris dalam AYAT: kod -> (gaya, [baris ayat]).
"""
AWAL = "Create a hand-lettered quote poster in portrait 2:3 format. Flat pure white lettering on a solid black background, no texture. "
AKHIR = " Crisp vector edges, no additional words, symbols, borders or signature, wide empty margins around the lettering."
BILANGAN = {2: "two", 3: "three", 4: "four", 5: "five"}
GAYA = {
    "skrip-bulat": "Style: professional brush-script hand lettering by a lettering artist, not a font. Slightly right-leaning letters, thick downstrokes and thinner upstrokes with rounded brush ends, tall narrow lowercase, small loops, a long sweeping entry stroke on each capital, the crossbar of the letter t drawn as one long tapering swash, one tapered horizontal stroke under the last line, the three lines tightly interlocked with even black gaps so the block reads as one compact shape.",
    "berus-tebal": "Style: professional brush-pen hand lettering by a lettering artist, not a font. Heavy tall condensed slanted letters with thick downstrokes and needle-thin hairlines, lines stacked so tightly that the strokes interlock, long thick brush swashes with split dry-bristle tips growing out of the capitals and crossbars, extra hairline loops that echo the letter outlines, and small round ink splatter dots around the edges.",
}
AYAT = {
    "brave": ("skrip-bulat", ["Take", "Brave", "Steps"]),
    "going": ("berus-tebal", ["Keep", "going", "You are", "close"]),
}


def arahan(kod):
    gaya, baris = AYAT[kod]
    ayat = ", ".join(f'"{b}"' for b in baris)
    return f"{AWAL}The text is {BILANGAN[len(baris)]} stacked lines reading exactly {ayat}. {GAYA[gaya]}{AKHIR}"
