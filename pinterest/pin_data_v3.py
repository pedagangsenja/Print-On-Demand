"""Kandungan 24 pin (set v3, 26 Dis 2026): 3 pin setiap produk, 24 bilik My mockup yang berbeza (tiada bilik berulang).
Jualan = Digital file + Printed poster (TANPA bingkai): jangan tulis "framed print" di mana-mana (PP5). Tajuk, huraian dan papan sama dengan set v2.
Setiap pin: (bilik, susun, isi, ay, ax, warna, jalur, papan, tajuk, huraian, ayat format, alt)
  bilik  = nombor My mockup (senarai.json)
  susun  = bawah | atas (jalur teks) | penuh (gambar sahaja)
  isi    = bahagian tinggi / lebar kotak gambar yang diambil poster + bingkai; ay, ax = agihan ruang kosong (0 = poster di atas / kiri)
  warna  = jalur 0 kelabu cerah, 1 krim, 2 gelap"""

BOARD = {"Motivation": "261560759547835708", "Office": "261560759547835763", "Gym": "261560759547835764"}
A = "Choose a printed poster in 5 sizes or a digital download you print yourself. The frame is not included."
A0 = "Choose a printed poster in 5 sizes or a digital download you print yourself. Sold without a frame."  # gambar tanpa bingkai
B = "Available as a matte printed poster, shipped rolled, or as print-ready digital files for 26 sizes. Frame not included."
C = "Order the printed poster or download the files and print them yourself. The frame is shown for illustration only."
C0 = "Order the printed poster, shipped rolled without a frame, or download the files and print them yourself."  # gambar tanpa bingkai

PIN = {
    175: ("show-up-early-manifesto", [
        ("M1320", "bawah", .7, .14, .4, 0, "Home gym wall art", "Gym", "Home Gym Wall Art: Show Up Early Manifesto Poster",
         "Twelve short rules in tall black capitals, set as one tight block. Gym motivation quotes for a home gym or garage gym, readable from across the room.", A,
         "White poster with twelve lines of bold black capitals starting Show up early, work in silence, in an oak frame on a sunlit cream wall above folded pink and white towels, a pink water bottle and a dumbbell."),
        ("M0003", "penuh", .8, .45, .5, None, "", "Motivation", "Motivational Manifesto Poster in Bold Black and White",
         "Show up early, work in silence, learn something daily. A bold typography poster with a full list of rules to live by, for a bedroom, office or studio wall.", B,
         "Close view of a white manifesto poster with twelve lines of bold black capitals, in a brown wood frame leaning on a peach wall beside a white jug of daisies, with leaf shadows in warm sunlight."),
        ("M1298", "atas", .7, .16, .36, 1, "Dorm room wall art", "Motivation", "Dorm Room Motivation: Show Up Early, Work in Silence Print",
         "A daily list of rules for a dorm room, study corner or first apartment. Motivational wall art in clean black and white that goes with any color.", C0,
         "White poster with twelve lines of black capitals ending Never quit on you, hung with two black clips on a white wall above a bed with pink and yellow cushions."),
    ]),
    154: ("ambition-definition", [
        ("M0008", "bawah", .8, .35, .45, 1, "Home office wall art", "Office", "Home Office Wall Art: Minimal Black Ambition Poster",
         "One word in the middle, a two-line definition at the bottom: wanting more, and being willing to earn it. A quiet motivational print for a home office.", A,
         "Black poster with the word Ambition in white and a small definition below, in an oak frame on a wooden desk beside white tulips in a round white vase."),
        ("M0318", "penuh", .84, .6, .5, None, "", "Motivation", "Ambition Definition Poster for a Desk or Gallery Wall",
         "A minimal definition print in black and white. It works alone above a desk or as the dark piece in a gallery wall.", B,
         "Close view of a black poster with the single word Ambition in white, in a light wood frame against a pale green wall, with soft orange poppies in the foreground."),
        ("M0838", "atas", .8, .4, .4, 2, "Minimal black wall art", "Office", "Black Typography Print With One Word: Ambition",
         "Minimalist typography wall art with a lot of empty space around one word. For an office, a living room or a studio that likes simple lines.", C,
         "Black poster reading Ambition in a thin black frame, leaning on a cream wall with striped sunlight beside a small olive tree in a white pot."),
    ]),
    133: ("start-where-you-are", [
        ("M1299", "bawah", .7, .12, .12, 2, "Motivation for your desk", "Office", "Start Where You Are Poster for a Home Studio or Desk",
         "A bold white headline on black with a short paragraph underneath: use what you have, do what you can. Home office motivation for the start of a new project.", A,
         "Black poster with the white headline Start where you are and a short paragraph, in an oak frame on a sunny cream wall above a desk with a coffee cup on a pink book."),
        ("M0267", "penuh", .8, .45, .5, None, "", "Motivation", "Motivational Wall Art: Start Where You Are, Black and White",
         "You do not need better timing or a clearer plan to take the first step. Black and white motivational wall art for a bedroom, studio or office.", B,
         "Close view of a black poster with the white headline Start where you are in a brown wood frame, on a wooden sideboard against a pink wall lit by the glow of a rattan lamp."),
        ("M0189", "atas", .8, .35, .5, 0, "New start wall art", "Motivation", "New Beginnings Quote Print: Start Where You Are",
         "A new beginnings quote for a first apartment, a new job or a fresh year. Heavy white type on black, with a short serif paragraph to read up close.", C,
         "Black poster with the white headline Start where you are in an oak frame, standing on a wooden floor beside a small stool, a green plant and a round woven rug."),
    ]),
    112: ("circle-back-never", [
        ("M1301", "bawah", .7, .14, .5, 0, "Funny office wall art", "Office", "Funny Office Wall Art: Sure, I'll Circle Back on That Never",
         "One big Sure in heavy black letters, then the punchline in small capitals. Dry office humor for a cubicle, a home desk or a meeting room.", A0,
         "Cream poster with a large black word Sure and the line I'll circle back on that never, taped to a pink wall above a desk with two books, a white mug and white tulips."),
        ("M0796", "penuh", .88, .5, .5, None, "", "Office", "Office Humor Poster for a Home Desk or Break Room",
         "For everyone who has read one circle back email too many. A funny typography poster in black on warm cream that still looks good on the wall.", B,
         "Cream poster with the large black word Sure and a small punchline, in an oak frame lying on a wooden table beside a cream mug, seen from above in morning light."),
        ("M0610", "atas", .8, .4, .4, 1, "Coworker gift idea", "Office", "Coworker Leaving Gift Idea: Funny Circle Back Print",
         "A small joke for a coworker who is leaving, a new manager or a work friend. The digital file can be printed the same day.", C,
         "Cream poster reading Sure, I'll circle back on that never, in a thin black frame standing on two books against a peach wall, beside peach peonies in a glass vase."),
    ]),
    91: ("hope-is-a-small-light", [
        ("M1306", "bawah", .69, .12, .38, 1, "Hope quote wall art", "Motivation", "Hope Quote Wall Art for a Bedroom or Reading Corner",
         "Hope is a small light you carry. A gentle quote in script and spaced capitals for a bedroom wall, a reading nook or a quiet corner.", A,
         "White poster with the word Hope in script and lines of spaced black capitals, in an oak frame on a cream wall above a green velvet armchair with a cream cushion."),
        ("M0141", "penuh", .8, .45, .5, None, "", "Motivation", "Inspirational Quote Print: Hope Is a Small Light",
         "On the darkest days it is enough to show you the next step. An inspirational quote print for a friend who is having a hard season, or for yourself.", B,
         "Close view of a white poster with the quote Hope is a small light you carry, in an oak frame leaning on a peach wall in striped sunlight beside an olive tree."),
        ("M1291", "atas", .68, .12, .5, 2, "Above bed wall art", "Motivation", "Above Bed Wall Art: Script Hope Poster in Black and White",
         "Soft script at the top and bottom, clean capitals in between. Bedroom quote wall art that stays calm above a bed or on a dresser.", C,
         "White poster with script and capital lettering reading Hope is a small light, in a dark wood frame on a pink wall above a bed with a rattan headboard and white pillows."),
    ]),
    70: ("courage-definition", [
        ("M0366", "bawah", .8, .4, .5, 2, "Courage definition print", "Motivation", "Courage Definition Print in Warm Cream and Black",
         "The quiet choice to move forward while your hands are still shaking. A dictionary-style definition print for a bedroom, office or entry.", A,
         "Cream poster with the word Courage in serif capitals over light script and a dictionary definition, in an oak frame against a pink wall beside pink peonies."),
        ("M0044", "penuh", .8, .45, .5, None, "", "Office", "Dictionary Style Wall Art: Courage Definition Poster",
         "Definition wall art on a warm cream background, with serif capitals and a light script behind them. A calm piece for an office or living room.", B,
         "Close view of a cream Courage definition poster in an oak frame, standing on a wooden shelf against a sage green wall beside white daisies."),
        ("M0293", "atas", .8, .4, .5, 0, "Hallway wall art", "Motivation", "Hallway Wall Art Idea: Courage Definition in Serif Type",
         "Courage is deciding that something else matters more. An inspirational definition print to walk past every morning, in cream and soft black.", C,
         "Cream Courage definition poster in an oak frame, leaning on a cream wall on wooden stairs in warm sunlight."),
    ]),
    49: ("do-it-for-future-you", [
        ("M1308", "bawah", .54, .08, .5, 1, "Gym motivation poster", "Gym", "Gym Motivation Poster: Do It for Future You",
         "Heavy white letters on black for the wall you look at before a workout. Motivational wall art for a home gym, with a short paragraph to read up close.", A,
         "Black poster with the white headline Do it for future you in a black frame, on a cream wall above a wooden bench with folded towels, a dumbbell and a green exercise mat."),
        ("M0783", "penuh", .8, .45, .5, None, "", "Motivation", "Study Motivation Wall Art in Bold Black and White",
         "Do it for future you: the early night, the saved dollar, one more page. Study motivation wall art for a dorm room, desk or bedroom.", B,
         "Close view of a black poster with the white headline Do it for future you, in a black frame leaning on a pale yellow wall beside eucalyptus in a cream vase."),
        ("M0959", "atas", .76, .2, .5, 0, "Quote print for your desk", "Motivation", "Do It for Future You Quote Print for a Desk or Bedroom",
         "Every choice today is a gift or a bill for the person you will be next year. A black and white quote poster for goals that take time.", C,
         "Black poster with the white headline Do it for future you in an oak frame, on a pale blue wall above a wooden desk with a pink book and pink tulips by a window."),
    ]),
    28: ("its-not-luck", [
        ("M1332", "bawah", .55, .1, .3, 2, "Home gym motivation", "Gym", "It's Not Luck Poster: Home Gym Motivation in Black",
         "It's not luck. It's the work you do when no one is watching. A black gym poster with wide white capitals for a home gym or locker room.", A,
         "Black poster with white capitals reading It's not luck, it's the work you do when no one is watching, in a black frame above a pink towel and two dumbbells on a wooden bench."),
        ("M0728", "penuh", .8, .45, .82, None, "", "Gym", "Workout Room Wall Art: The Work No One Is Watching",
         "Five lines of spaced white capitals on black. Motivational wall art for early training sessions, long study nights and quiet hours at a desk.", B,
         "Close view of a black poster with five lines of spaced white capitals, in an oak frame leaning on a white wall beside a sunny window on a wooden floor."),
        ("M1312", "atas", .68, .14, .72, 1, "Office motivation print", "Motivation", "Office Motivation Print: It's Not Luck, It's the Work",
         "Motivational quotes for an office wall do not have to be loud. White letters on black, simple enough for a living room or a workspace.", C,
         "Black poster with white capitals reading It's not luck, in a black frame on a beige wall above a wooden desk with a coffee mug on two books."),
    ]),
}
