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
# 14 gaya tulisan tangan comel (26 Dis 2026): huruf asing-asing, tegak, hujung bulat. nama: (bahan huruf, huraian); teks sahaja, tiada rujukan
COMEL = {
    "marker-besar": ("rounded marker capital", "The letters are upright hand-printed capitals drawn with one fat round-tipped marker: every stroke has the same heavy thickness and a fully round end, corners are soft and curves are a little lopsided. The capitals stand separately with small even gaps, are all about the same height, and wobble slightly up and down like neat playful handwriting. The A has a low crossbar, the R and K kick out one short leg, the S is plump. The lines are centered and sit close together, so the words make one chunky friendly block."),
    "berus-tinggi": ("tall brush-pen capital", "The letters are tall, narrow, upright hand-lettered capitals made with a soft brush pen: heavy thick vertical strokes, clearly thinner horizontal strokes and curves, and smooth rounded ends. They stand shoulder to shoulder with very thin even gaps, their tops slightly uneven, with crossbars and bowls sitting high so the legs look long. The lines are packed tightly on top of each other and centered, so the words make one dense cheerful column."),
    "marker-cetak": ("rounded marker print", "The letters are upright hand-printed upper and lower case, drawn with one fat round-tipped marker: every stroke has the same heavy thickness and a fully round end. The bowls of a, e, d and o are wide, round and open, the stems are short, and the letters stand separately, each tilted a tiny bit differently, like a teacher's neat marker writing. The lines are centered and sit close together."),
    "marker-campur": ("chunky mixed-case marker", "The letters are upright, narrow and very heavy, drawn with one thick marker with fully round ends and small counters. Most letters are capitals, and the letter e appears in its round lowercase shape, drawn at the same tall height as the capitals beside it. The letters stand separately with thin even gaps, and the lines are packed closely and centered, so the words make one bold compact block."),
    "gebu": ("chubby bubble capital", "The letters are upright hand-drawn capitals that look soft and inflated, with very fat even strokes, fully round ends and tiny counters, like dough cut-outs lying flat. They are narrow, stand so close that neighbours almost touch, and bounce a little: each letter tilts a few degrees and sits slightly higher or lower than the next. The R has one short kicked-out leg and the S is plump. The lines nest closely and are centered, so the words make one plump block."),
    "kecil-melantun": ("bold bouncy lowercase marker", "The letters are all lowercase, hand-printed with a thick felt marker: heavy strokes of nearly even thickness with soft round ends. The letters stand separately and bounce along the line, each one at a slightly different height and tilt, with round bowls and short stems, and the tails of y and g hang loosely. The lines are centered and tucked closely together."),
    "gelung-marker": ("looped lowercase marker", "The letters are all lowercase, drawn with a medium thick marker with round ends and even stroke thickness, halfway between print and script: a few neighbours touch, most stand apart. The tall letters f, d and t carry one small open loop, the y ends in a looped tail, and the bowls are small and round. The writing is upright, relaxed and bouncy, and the lines are centered and sit close together."),
    "kurus-tinggi": ("tall skinny marker print", "The letters are upright hand-printed upper and lower case, tall and narrow, drawn with one medium marker line of even thickness with round ends. The capitals and the stems of l, t, b and h are very long, the bowls of a, e, o and g are small narrow ovals sitting low, and the letters stand separately with airy even gaps. The g has a long swinging tail. The lines are centered, and the long stems of one line reach up between the letters of the line above."),
    "caps-tinggi-nipis": ("tall thin monoline capital", "The letters are very tall, very narrow upright capitals drawn with one thin even pen line with round ends. The O is a long narrow oval closed with a tiny loop at its top, the M is tall with slightly curved legs, the E has three short arms, and the K stands on long straight legs. The letters stand separately with roomy even gaps, all about the same height, neat but clearly handwritten. The lines are centered and stacked with small gaps."),
    "caps-tebal-tinggi": ("tall bold marker capital", "The letters are tall, narrow upright capitals hand-printed with a thick soft marker: heavy even strokes with rounded ends. The bars of E and H sit low on the letter, the widths are slightly uneven and the tops wobble a little, so the words look handmade and warm. The letters stand separately with thin even gaps, and the lines are centered and sit close together."),
    "caps-bola": ("tall storybook capital", "The letters are tall, narrow upright capitals drawn with one even medium line, and every free stroke end finishes in a small solid round ball, like a storybook serif. The crossbars sit low, the S and U are long and slim, and the letter e appears in its round lowercase shape drawn as tall as the capitals. The letters stand separately with even gaps and sway gently left and right. The lines are centered and stacked closely."),
    "campur-kemas": ("neat mixed-case marker", "The letters are upright, hand-printed with one medium thick marker line of even thickness with round ends. Most letters are capitals, and the letter a appears in its round lowercase shape, drawn at exactly the same height as the capitals beside it, so each line reads as one even ribbon. The shapes are simple, round and tidy with open bowls, standing separately with even gaps. The lines are centered with small equal gaps between them."),
    "cetak-kemas": ("neat round handwriting print", "The letters are upright, hand-printed in upper and lower case with one medium pen line of perfectly even thickness with round ends. The bowls are big open circles, the stems are straight, the a is one circle with a stem, and the letters stand separately with generous even gaps, clean like careful classroom handwriting, with tiny differences from letter to letter. All lines have the same letter size, are centered and are evenly spaced."),
    "gelung-halus": ("fine loopy lowercase handwriting", "The letters are all lowercase, drawn with one fine even pen line with round ends. The shapes are wide, round and airy: the f, g and k carry open loops, the r and w begin with a small hooked entry stroke, and the letters stand separately or just touch. The writing is upright, light and slightly bouncy, and the lines are centered with even gaps."),
}
GAYA.update({k: ("Flat black lettering on a plain white background, no texture, crisp vector edges.", TEGAK, "Style: " + h) for k, (_, h) in COMEL.items()})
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


# ---------------------------------------------------------------------------------------------------------------------------
# FONT AI (26 Dis 2026, thread Font Sendiri 1): setiap model melukis abjad yang sama untuk dijadikan fail font (OTF).
# Satu gaya = marker bulat tebal tegak (selera Azim: strok tebal, tegak, huruf asing-asing, hujung bulat). Teks sahaja, tiada
# gambar rujukan dan tiada nama font orang lain. Huruf mesti berasingan supaya boleh dipotong satu-satu.
# kod: HU = huruf besar, HL = huruf kecil, HN = nombor + tanda; "HU@7" = benih 7.
SPESIMEN = (1024, 1024)
PEN = ("hand-printed with one fat round-tipped black marker. Every stroke has the same heavy thickness and a fully round end; "
       "corners are soft and curves are slightly lopsided, like the neat, friendly handwriting of one person. All letters share the same "
       "height, the same stroke weight and the same pen, with small natural wobbles from letter to letter.")
HURUF = {
    "HU": ("the 26 capital letters of the alphabet", ["A B C D E F G", "H I J K L M N", "O P Q R S T U", "V W X Y Z"],
           "The A has a low crossbar, the R and K kick out one short straight leg, the S is plump, the O is a round oval and the M and W have pointed middles."),
    "HL": ("the 26 lowercase letters of the alphabet", ["a b c d e f g", "h i j k l m n", "o p q r s t u", "v w x y z"],
           "The a and g are simple one-story shapes, a round circle with a straight stem. The bowls of b, d, o, p and q are wide round circles, the stems "
           "of b, d, f, h, k, l and t are tall, the tails of g, j, p, q and y hang below the line, and the i and j carry round dots."),
    "HN": ("the ten digits and three symbols", ["0 1 2 3 4", "5 6 7 8 9", "! ? &"],
           "The digits are simple and round, the 1 has a short flag at its top, the 4 is open at the top, and the ampersand is one looping stroke."),
}
GAYA["spesimen"] = ("Flat black ink on a plain white background.", SPESIMEN, "")
for _k, (_n, _b, _h) in HURUF.items():
    AYAT[_k] = ("spesimen", _b)


def spesimen(kod):
    nama, baris, ciri = HURUF[kod]
    teks = "\n".join(f'"{b}"' for b in baris)
    return (f"Hand-lettering alphabet sheet, flat black ink artwork on a plain white background, seen straight on. {nama[0].upper() + nama[1:]} are "
            f"{PEN} They are arranged in {BILANGAN[len(baris)]} centered rows with wide even spacing, reading exactly:\n{teks}\n"
            "Each character appears once, in this order, large and upright, standing alone with a clear white gap around it so that no two "
            f"characters touch. {ciri} Every character is one solid flat black shape with smooth clean edges, and these characters are the only "
            "thing on the sheet.")


_arahan_asal = arahan


def arahan(kod):  # noqa: F811  (kod HURUF guna arahan abjad; yang lain kekal)
    k = kod.split("@")[0]
    return spesimen(k) if k in HURUF else _arahan_asal(kod)
