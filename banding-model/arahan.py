"""Arahan (teks sahaja) untuk jana lettering. Setiap model menerima arahan yang sama tepat.

Ayat baharu = satu baris dalam senarai.txt: kod | gaya | baris / baris / baris. 10 gaya = 10 gambar contoh lettering tangan (R1-R10).
Kod boleh diikuti benih: "A01@7" = ayat A01 dengan benih 7 (cubaan lain bagi ayat yang sama); tanpa @ = benih 42.
Huruf putih rata supaya boleh ditukar ke vektor; bintik / kain ditambah kemudian pada saiz cetak.
Lepas jana: condong.py menaikkan garis dasar dan mencondongkan huruf ikut ukuran gambar contoh.
Huruf memenuhi bingkai: tepi kosong ditambah kemudian semasa disusun atas poster, jadi tiada piksel dibazirkan.
"""
import os

AWAL = "Create a hand-lettered quote artwork. {warna} "
AKHIR = " The lettering block is large and fills most of the frame, with a small even margin on every side. Every letter is drawn by hand by a professional lettering artist, not a font. Exact spelling, no additional words, no symbols, no border, no signature."
PUTIH = "Flat pure white lettering on a solid black background, no texture, crisp vector edges."
BILANGAN = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen"}
KUNCI = " Dynamic lockup: every baseline climbs from lower left to upper right at a steep angle, and the lines nest into each other, tall strokes of one line pushing up into the gaps of the line above, so there is no straight empty strip between the lines."
TEGAK, LEBAR = (640, 960), (960, 640)
# gaya: (warna, saiz kanvas, huraian)
GAYA = {
    "berus-kering": ("Black ink lettering on a plain white background.", TEGAK, "Style: bold expressive brush-pen script. Strongly slanted lowercase letters drawn with a loaded round brush, thick downstrokes, quick tapered exit strokes with dry split bristle ends. Strong size contrast between lines: the words {besar} are huge, the other lines are small quick brush handwriting tucked between them. The whole block climbs to the right, with one fast tapered brush underline below the last line."),
    "berus-tebal": ("White paint-brush lettering on a solid black background.", TEGAK, "Style: bold expressive brush-pen script with street-art energy. Strongly slanted joined letters drawn fast with a loaded round brush, very thick downstrokes, quick tapered exit strokes with dry split bristle ends. All lines are large and squeezed together so the tall strokes of one line cut into the line above. The crossbar of one letter is one long thick brush slash that shoots out past the word, the last letter ends in one long thick tail that sweeps down to the left, and small round paint droplets are sprayed around the edges. The whole block climbs to the right."),
    "potong-tebal": ("White paint-brush lettering on a solid black background.", TEGAK, "Style: bold graffiti brush capitals. Fat strongly slanted capital letters painted fast with a wide flat brush, each stroke a single thick slab with a rough dry-brush end, long horizontal strokes that overshoot past the letter, letters of different heights jammed together and overlapping, no gaps between lines, small short white dashes and flecks flying off around the word edges. The whole block climbs steeply to the right."),
    "logo-marker": (PUTIH, LEBAR, "Style: fast brush-marker logotype script. Strongly slanted, high contrast, pointed blade-like terminals, the block climbing to the right, a separate tapered bar stroke above and another below that lock the lines into one compact badge shape."),
    "papan-tanda": (PUTIH, LEBAR, "Style: sign-painter script. Strongly slanted letters with high contrast between thick downstrokes and thin joins, sharp flat pen terminals, and long ribbon flourishes that grow out of the first capital, the last letter and the descenders, each flourish swelling thick in the middle and tapering to a point at both ends, wrapping above, between and below the lines."),
    "logo-berat": ("Flat cream lettering on a solid charcoal black background, no texture, crisp vector edges.", LEBAR, "Style: very heavy joined brush-script logotype, no serifs. Fat slanted connected lowercase letters fused together where they touch, small sharp teardrop counters, flat chisel-cut stroke ends with crisp corners. The first capital is giant and its top stroke curls far to the left past the word. One thick arched swoosh grows out of a letter and runs under each line. The two lines nest into each other with no gap, and the whole block climbs steeply to the right."),
    "marker-bersudut": ("Flat white paint-marker lettering on a solid black background.", TEGAK, "Style: bold graffiti chisel-marker capitals. Fat strongly slanted angular capital letters written fast with a wide flat marker, each stroke a single solid white slab with a straight diagonal cut end, no outlines and no inner lines, long strokes that overshoot past the letter and stab into the next line, letters of very different heights jammed together, no gaps between lines. The whole block climbs steeply to the right."),
    "skrip-bulat": (PUTIH, TEGAK, "Style: bold modern brush script by a lettering artist. Letters lean slightly right, heavy downstrokes, a little thinner upstrokes, blunt rounded brush ends, simple confident shapes, no thin decorative curls. Each capital has one long heavy entry stroke, the crossbar of the t is one long heavy tapering swash that fills the space between two lines, one short tapered stroke sits under the last line." + KUNCI),
    "satu-garis": (PUTIH, TEGAK, "Style: bold rounded monoline script drawn with one thick marker. Every stroke has exactly the same thickness and round ends, letters slanted to the right and joined. Simple and clean: only three flourishes in the whole design, the first capital starts with one big round open loop, the last letter of the last line ends in one looping ribbon tail that runs back under the line, and one small solid heart sits at the end of that ribbon, below all the words. No other curls, dots or marks around the words." + KUNCI),
    "ikal-padat": (PUTIH, TEGAK, "Style: heavy rounded retro script, flat with no shading. Thick bulbous letters with ball terminals, big curled swashes that roll into circles, lines packed so tightly that the curls of one line fill the holes of the next, only thin even black gaps left between all strokes, the whole block forming one dense egg-shaped mass." + KUNCI),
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
    # ujian bilangan patah kata pada poster (W01 = 1 patah ... W40 = 40 patah)
    "W01": ("berus-kering", ["Brave"]),
    "W02": ("berus-kering", ["Stay", "Kind"]),
    "W04": ("berus-kering", ["Small steps", "every day"]),
    "W08": ("berus-kering", ["Some days", "you just have", "to begin", "again"]),
    "W12": ("berus-kering", ["You do not", "have to be", "perfect to be", "truly worth loving"]),
    "W16": ("berus-kering", ["The day you", "plant the seed", "is not the day", "you eat the fruit", "be patient"]),
    "W20": ("berus-kering", ["Be the reason", "someone smiles today", "and the calm", "someone remembers", "when the whole", "world gets loud", "again and again"]),
    "W24": ("berus-kering", ["Some people arrive", "and make such", "a beautiful noise", "in your life", "that you stop", "missing the silence", "you once needed", "every single night"]),
    "W30": ("berus-kering", ["Slow mornings and", "strong coffee and", "an open window", "taught me more", "about happiness than", "all the busy", "years I spent", "chasing things that", "never waited for", "me to arrive"]),
    "W40": ("berus-kering", ["One day you will", "look back and see", "that the quiet years", "were not wasted time", "they were deep roots", "growing under the snow", "holding you very still", "until the warm season", "came back to you", "and you finally bloomed"]),
    "W50": ("berus-kering", ["Wake up before the noise", "and pour something warm", "sit beside the window", "until the sky turns gold", "write down three things", "you would hate to lose", "then carry that short list", "gently through the day", "because gratitude is quiet", "work that changes everything", "softly from deep within us all"]),
    "W60": ("berus-kering", ["In this house we laugh", "too loud and eat dessert", "before dinner on Sundays", "we say sorry first and", "mean it every single time", "we dance in the kitchen", "forgive the broken plates", "hug longer than needed and", "leave the porch light on", "so everyone who wanders far", "from this small front door", "can always find the way", "back home"]),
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


def gaya(kod):
    return AYAT[kod.split("@")[0]][0]


def saiz(kod):
    return GAYA[gaya(kod)][1]


def arahan(kod):
    kod = kod.split("@")[0]
    nama, baris = AYAT[kod]
    warna, _, huraian = GAYA[nama]
    ayat = ", ".join(f'"{b}"' for b in baris)
    besar = " and ".join(f'"{b}"' for b in BESAR.get(kod, [baris[0], baris[-1]]))
    return f"{AWAL.format(warna=warna)}The text is {BILANGAN[len(baris)]} stacked lines reading exactly {ayat}. {huraian.replace('{besar}', besar)}{AKHIR}"
