"""Arahan khas FLUX 3 Image Klein, ikut format rasmi "prompt upsampler" Black Forest Labs (system_prompts.json, 25 Dis 2026).

Teks sahaja (kapsyen): satu perenggan 100-350 patah kata: medium dan gaya dahulu, latar, kemudian huruf; ayat pada poster ditulis tepat
dalam tanda petikan dengan pecahan baris; nyatakan apa yang ADA (bukan "tiada itu, tiada ini"); tiada kata pujian.
Dengan rujukan (suntingan): 50-150 patah kata: apa yang diambil daripada gambar pertama, apa yang baharu.
"""
from arahan import AYAT, BESAR, BILANGAN, COMEL

HITAM = ("Black-and-white typographic poster artwork, flat graphic painting seen straight on.", "The background is one flat solid black field.", "white")
PUTIH = ("Black-and-white typographic poster artwork, flat ink painting seen straight on.", "The background is one flat plain white field.", "black")
RATA = ("Black-and-white typographic poster, flat vector artwork seen straight on.", "The background is one flat solid black field.", "white")
RATA_PUTIH = ("Black-and-white typographic poster, flat vector artwork seen straight on.", "The background is one flat plain white field.", "black")
KRIM = ("Two-color typographic logo artwork, flat vector shapes seen straight on.", "The background is one flat charcoal black field.", "cream")
NAIK = "Every line climbs from lower left to upper right at about fifteen degrees, and the lines are packed so closely that the tall letters of one line reach up into the gaps of the line above."
# gaya: (palet, bahan huruf, huraian; {a} = kata pertama, {z} = kata terakhir)
GAYA = {
    "berus-kering": (PUTIH, "brush-pen script", "The letters are joined lowercase script painted fast with a loaded round brush, slanted strongly to the right, with thick wet downstrokes, thin quick upstrokes and stroke ends that split into dry bristle marks. {besar}The whole block climbs gently to the right. Under the last line one fast tapered brush stroke runs as an underline."),
    "berus-tebal": (HITAM, "brush-pen script", "The letters are joined lowercase script painted fast with a loaded round brush, slanted strongly to the right, with very thick downstrokes, thin upstrokes and stroke ends that split into dry bristle tips. " + NAIK + " One crossbar stretches into a long thick brush slash that runs past the end of its word, and the last letter of \"{z}\" ends in a long thick tail that sweeps down and back to the left under the block. Two hairline loops follow the outline of the capitals, and small round paint droplets sit around the outer edge."),
    "potong-tebal": (HITAM, "brush capital", "The letters are fat slanted capitals painted with a wide flat brush, each stroke one thick solid slab whose end breaks into two or three blunt bristle fingers. Horizontal strokes overshoot past their letters, letter heights are uneven, and neighbouring letters touch and overlap. " + NAIK + " Short dashes and flecks of the same paint fly off around the outer edge of the words."),
    "logo-marker": (RATA, "brush-marker logotype script", "The letters are joined script, slanted strongly to the right, with thick downstrokes, thin joins and pointed blade-like stroke ends. Both lines climb to the right and sit close together. One separate tapered bar floats above the first line at the upper right, and one longer tapered bar runs under the last line, so the outline of the whole block is a compact slanted badge."),
    "papan-tanda": (RATA, "sign-painter script", "The letters are joined script, slanted strongly to the right, with thick downstrokes, thin joins and flat sharp pen-cut ends. Long ribbon strokes grow out of the letters: one starts at the first capital and arcs over the top line, one leaves the middle and runs between the lines, one leaves the last letter of \"{z}\" and curls back under the block. Each ribbon is thick in the middle and pointed at both ends."),
    "logo-berat": (KRIM, "heavy logotype script", "The letters are very fat joined script, slanted to the right, touching and fused where they meet, with small teardrop counters and flat chisel-cut stroke ends with sharp corners. The first capital is giant and its top stroke curves far out to the left. " + NAIK + " One thick arched swoosh grows out of a letter and runs under each line."),
    "marker-bersudut": (HITAM, "graffiti marker capital", "The letters are tall slanted angular capitals written fast with a wide chisel marker, each stroke one solid slab with a straight diagonal cut end. Long strokes overshoot their letters and stab into the next line, letter heights are very uneven, and the letters are wedged together with thin gaps. " + NAIK),
    "skrip-bulat": (RATA, "brush script", "The letters are bold rounded script leaning slightly to the right, with heavy downstrokes, a little thinner upstrokes, blunt round brush ends, small loops and tall narrow lowercase. Every line climbs gently from lower left to upper right. Each capital begins with one long heavy entry stroke that curls at its start. The crossbar of a t stretches into one long tapering swash that fills the space between two lines, and one short tapered stroke sits under the last line. The lines interlock with even gaps, so the block reads as one compact shape."),
    "satu-garis": (RATA, "monoline script", "The letters are joined rounded script drawn with one thick marker: every stroke has exactly the same thickness and round ends, slanted to the right. " + NAIK + " The first capital starts with one big open loop, the last letter of \"{z}\" ends in a looping ribbon tail that runs back under the block, and one small solid heart sits inside a loop at the right edge."),
    "ikal-padat": (RATA, "retro script", "The letters are heavy rounded joined script with ball-shaped stroke ends and big curled swashes that roll into circles. The curls of one line fill the gaps of the next, one stroke passes over another with a thin even black gap at the crossing, and the whole block forms one dense egg-shaped mass that climbs to the right."),
}
GAYA.update({k: (RATA_PUTIH, bahan, huraian) for k, (bahan, huraian) in COMEL.items()})
TEMPAT = {1: ["across the middle"], 2: ["in the upper half", "in the lower half"]}


def _asas(kod):
    kod = kod.split("@")[0]
    gaya, baris = AYAT[kod]
    palet, bahan, huraian = GAYA[gaya]
    # sebut "baris lain" hanya jika memang ada: jika tidak, FLUX 3 mereka tulisan tambahan (ujian W01)
    # dan besarkan baris pendek sahaja: baris panjang yang dipaksa besar jadi sempit lalu salah eja (ujian W12, "truly worth loving")
    pendek_ = [f'"{b}"' for b in BESAR.get(kod, [baris[0], baris[-1]]) if len(b) <= 10] if len(baris) > 2 else []
    besar = " and ".join(pendek_) + (" are" if len(pendek_) > 1 else " is") + (
        " three times larger than the other lines, which are small quick brush handwriting tucked between them. ") if pendek_ else ""
    huraian = huraian.format(a=baris[0].split()[0], z=baris[-1].split()[-1], besar=besar)
    return baris, palet, bahan, huraian


def kapsyen(kod):
    baris, (medium, latar, warna), bahan, huraian = _asas(kod)
    n = len(baris)
    cat = "painting" in medium
    teks = "\n".join(baris)
    if n == 1:
        susun = f'The single word sits across the middle of the frame.' if " " not in baris[0] else "The line sits across the middle of the frame."
    else:
        tempat = TEMPAT.get(n) or ["at the top"] + ["below it"] * (n - 2) + ["at the bottom"]
        susun = "From top to bottom: " + ", ".join(f'"{b}" {t}' for b, t in zip(baris, tempat)) + "."
    bil = "one line" if n == 1 else f"{BILANGAN[n]} stacked lines"
    return (f'{medium} {latar} One large block of {warna} {"hand-painted " if cat else ""}{bahan} lettering fills the frame with a narrow even margin and reads, in {bil}, "{teks}". '
            f"{susun} {huraian} "
            + (f"The {warna} paint is opaque and even with crisp edges" if cat else f"Every stroke is one solid flat {warna} shape with smooth clean edges, like cut paper")
            + ", and the lettering is the only thing in the frame.")


def sunting(kod):
    baris, (_, latar, warna), bahan, _ = _asas(kod)
    n = len(baris)
    bil = "one line" if n == 1 else f"{BILANGAN[n]} stacked lines"
    teks = "\n".join(baris)
    return (f"Create a new typographic poster that takes only the lettering style from the first image: the {bahan} with its stroke thickness, slant, stroke ends, "
            f'swashes and tight line stacking. The newly drawn text is {bil} reading "{teks}", in {warna}, large in the frame with a narrow even margin. '
            f"Every letter is drawn fresh for these words, the lines climb to the right and interlock, and one long stroke grows out of a letter to fill the space beside or under the block. "
            f"{latar} These {len(teks.split())} words are the only text in the image.")


def pendek(kod):
    baris, (_, _, warna), bahan, _ = _asas(kod)
    return f'{bahan} poster that says "{" ".join(baris)}", {warna} lettering'


def panjang(kod):
    """Kapsyen + huraian setiap baris satu demi satu (~2x lebih panjang)."""
    baris, *_ = _asas(kod)
    b = kapsyen(kod)
    for i, x in enumerate(baris):
        for w in x.split():
            b += f' In line {i + 1}, the word "{w}" has {len(w)} letters, {", ".join(w)}, each with full thick strokes, its first letter the tallest and its last letter leaning into the next shape, with the same slant as its neighbours.'
    return b


# --- Pusingan 3 gaya comel (26 Dis 2026) ---
# Pusingan 1-2 nampak buruk kerana setiap baris diregang sama lebar (jadi tebal garisan berubah-ubah), bentuk huruf biasa sahaja dan tiada ruang kosong.
# Kapsyen baharu meniru cara gambar pratonton font / cetakan bilik dihuraikan: huruf sama tinggi, baris pendek kekal pendek, tepi kosong lebar.
WATAK = {
    "marker-besar": ("rounded marker capitals", "wide friendly capitals drawn with one thick round-tipped marker. The bars of A, E and H sit low, the leg of R is long and curved, the M has splayed legs, the S is a little bigger on top"),
    "berus-tinggi": ("tall skinny brush capitals", "tall slim capitals drawn with a soft brush pen, thick stems and slightly thinner bars with blunt round ends. B and R have a small high bowl and a long lower half, the bars of A, E and H sit low, and two T's side by side share one long bar"),
    "marker-campur": ("chunky mixed-case marker letters", "tall chunky capitals drawn with one thick round-tipped marker, mixed with a round lowercase e and a lowercase n and r that are as tall as the capitals. The K kicks its leg out, the bars sit low"),
    "gebu": ("bubbly tall capitals", "tall narrow bubbly capitals drawn with one thick round-tipped marker. The bars of A, E, F and R sit low, the legs of R and K kick outward, the S is top-heavy, the Y has a curved tail"),
    "kecil-melantun": ("chunky bouncy lowercase letters", "chunky lowercase letters drawn with a thick felt marker. The m has uneven humps, the t is tall with a short tilted bar, the l is one long stick, the y and g have long curled tails"),
    "gelung-marker": ("loopy lowercase marker letters", "round lowercase letters drawn with one medium-thick marker line, relaxed like cursive but mostly unjoined. The f, d and y have open loops, the s is small and curly, the g has a big round tail"),
    "caps-tebal-tinggi": ("tall bold marker capitals", "tall narrow capitals drawn with one thick soft marker. The bars of A, E and H sit low, the U and O are long and slim, the G has a short flat shelf, the W has uneven points"),
    "cetak-kemas": ("neat round handwriting", "neat upright handwriting in upper and lower case drawn with one medium marker line. The tall letters are twice as high as the small ones, the f has a wide hook, the r is a short stem with a curl, the y has a curved tail"),
    "kecil-bulat": ("round lowercase marker letters", "round calm lowercase letters drawn with one medium-bold marker line. The o, b and c are full circles, the z is wide, the y has one curved tail, the h has a tall stem"),
}
CAPS = {"marker-besar", "berus-tinggi", "marker-campur", "gebu", "caps-tebal-tinggi"}


def _comel(kod):
    gaya, baris = AYAT[kod.split("@")[0]]
    baris = [b.upper() for b in baris] if gaya in CAPS else baris
    nama, watak = WATAK[gaya]
    return baris, nama, watak, f"{BILANGAN[len(baris)]} short centered lines"


SUSUN = ("All lines use the same letter height and the same stroke thickness, so a short word makes a short line and a long word makes a long line. "
         "The letters sit close together and hop slightly up and down, each tilted a few degrees, and the lines sit close together. "
         "The whole block is about two thirds as wide as the page, with wide empty space on every side.")


def pratonton(kod):
    """Gaya gambar pratonton font kraf."""
    baris, nama, watak, bil = _comel(kod)
    teks = "\n".join(baris)
    return (f'Preview picture of a cute handwritten display font, the kind crafters use for wooden signs, mugs and nursery prints: {nama}, solid black on a plain white background. '
            f'The sample text reads, in {bil}, "{teks}". The letters are {watak}. {SUSUN} Every letter is one solid flat black shape with smooth clean edges.')


def cetakan(kod):
    """Gaya cetakan bilik oleh pelukis huruf, dengan sedikit hiasan."""
    baris, nama, watak, bil = _comel(kod)
    teks = "\n".join(baris)
    return (f'Hand-lettered quote print by a modern lettering artist, cute and cozy, solid black ink on plain white paper, scanned flat. '
            f'The lettering reads, in {bil}, "{teks}". The letters are {watak}. {SUSUN} One small solid heart sits beside the last word and two tiny four-pointed sparkles sit at the upper corner of the block. '
            f'Every letter is one solid flat black shape with smooth clean edges.')


def berwarna(kod, huruf="raspberry pink", latar="pale pink and cream vertical stripes, each stripe about one tenth of the page wide"):
    baris, nama, watak, bil = _comel(kod)
    teks = "\n".join(baris)
    return (f'Cute preppy quote poster, flat vector art seen straight on. The background is {latar}. '
            f'The lettering is solid {huruf} and reads, in {bil}, "{teks}". The letters are {watak}. {SUSUN} Every letter is one solid flat {huruf} shape with smooth clean edges.')


def lukis_semula(kod):
    """Dengan rujukan rujukan/font/<kod>.png: ayat yang sama ditaip dengan font kita sendiri (OFL), FLUX melukis semula sebagai tulisan tangan."""
    baris, nama, watak, bil = _comel(kod)
    teks = "\n".join(baris)
    return (f'Redraw the lettering of the first image as original hand lettering by a modern lettering artist. Keep the same {bil} reading "{teks}", the same letter size, the same stroke thickness and the same wide empty white margin. '
            f'Every letter is drawn individually by hand: {watak}. The letters hop slightly up and down, each tilted a few degrees, and a letter that appears twice gets a slightly different shape each time. '
            f'Solid flat black letters with smooth clean edges on a plain white background.')


POSTER = {pratonton, cetakan, berwarna, lukis_semula}  # kanvas 2:3 dengan tepi kosong, bukan huruf penuh bingkai
