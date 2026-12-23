"""Kandungan 24 pin (set v2, 23 Dis 2026): 3 pin setiap produk, tiga bilik berbeza.
Jualan = Digital file + Printed poster (TANPA bingkai): jangan tulis "framed print" di mana-mana (PP5).
Setiap pin: (mockup, susun, tajuk jalur, papan, tajuk pin, huraian, alt).
  mockup  = "3d:<templat>" (bingkai 3D, mockup-3d/) atau nama fail mockup galeri laman
  susun   = bawah | atas (jalur teks) | penuh (mockup sahaja)"""

BOARD = {"Motivation": "261560759547835708", "Office": "261560759547835763", "Gym": "261560759547835764"}
F = [  # ayat format, bergilir ikut nombor pin
    "Choose a printed poster in 5 sizes or a digital download you print yourself. The frame is not included.",
    "Available as a matte printed poster, shipped rolled, or as print-ready digital files for 26 sizes. Frame not included.",
    "Order the printed poster or download the files and print them yourself. The frame is shown for illustration only.",
]
# kotak poster dalam mockup galeri 1600 px (x0, y0, x1, y1 sebagai pecahan), dibaca dengan mata
SOFA, PASU, LANTAI, DINDING, KONKRIT = (.21, .08, .80, .93), (.20, .06, .80, .95), (.20, .06, .82, .94), (.25, .09, .77, .83), (.20, .07, .79, .93)
S = "-poster-framed"

PIN = {
    175: ("show", [
        ("3d:T125-13", "bawah", "Home gym wall art", "Gym", "Home Gym Wall Art: Show Up Early Manifesto Poster",
         "Twelve short rules in tall black capitals, set as one tight block. Gym motivation quotes for a home gym or garage gym, readable from across the room.",
         "Large white poster with twelve lines of bold black capitals starting Show up early, work in silence, in a thin oak frame leaning on a white panelled wall beside pink flowers on a wooden stool."),
        ("show-up-early-manifesto" + S + "-8.webp", "penuh", "", "Motivation", "Motivational Manifesto Poster in Bold Black and White",
         "Show up early, work in silence, learn something daily. A bold typography poster with a full list of rules to live by, for a bedroom, office or studio wall.",
         "Close view of a white manifesto poster with twelve lines of bold black capitals, in a thin oak frame leaning on a white panelled wall.", SOFA),
        ("3d:T100-53", "atas", "Dorm room wall art", "Motivation", "Dorm Room Motivation: Show Up Early, Work in Silence Print",
         "A daily list of rules for a dorm room, study corner or first apartment. Motivational wall art in clean black and white that goes with any color.",
         "White poster with twelve lines of black capitals ending Never quit on you, in an oak frame on a herringbone floor beside a wooden sideboard with clay vases."),
    ]),
    154: ("ambition", [
        ("3d:T300-17", "bawah", "Home office wall art", "Office", "Home Office Wall Art: Minimal Black Ambition Poster",
         "One word in the middle, a two-line definition at the bottom: wanting more, and being willing to earn it. A quiet motivational print for a home office.",
         "Black poster with the word Ambition in white and a small definition below, in an oak frame leaning on a sunny yellow wall."),
        ("ambition-definition" + S + ".webp", "penuh", "", "Motivation", "Ambition Definition Poster for a Desk or Gallery Wall",
         "A minimal definition print in black and white. It works alone above a desk or as the dark piece in a gallery wall.",
         "Close view of a black poster with the single word Ambition in white, in a light wood frame leaning on a cream wall.", PASU),
        ("3d:T125-76", "atas", "Minimal black wall art", "Office", "Black Typography Print With One Word: Ambition",
         "Minimalist typography wall art with a lot of empty space around one word. For an office, a living room or a studio that likes simple lines.",
         "Black poster reading Ambition on a wooden floor between a green plant, a black floor lamp and a light gray armchair."),
    ]),
    133: ("start", [
        ("3d:T125-91", "bawah", "Motivation for your desk", "Office", "Start Where You Are Poster for a Home Studio or Desk",
         "A bold white headline on black with a short paragraph underneath: use what you have, do what you can. Home office motivation for the start of a new project.",
         "Black poster with the white headline Start where you are and a short paragraph, in an oak frame leaning on a tufted cream sofa in a bright room."),
        ("start-where-you-are" + S + "-8.webp", "penuh", "", "Motivation", "Motivational Wall Art: Start Where You Are, Black and White",
         "You do not need better timing or a clearer plan to take the first step. Black and white motivational wall art for a bedroom, studio or office.",
         "Close view of a black poster with the white headline Start where you are in an oak frame, leaning on a white wall in window light.", LANTAI),
        ("3d:T100-74", "atas", "New start wall art", "Motivation", "New Beginnings Quote Print: Start Where You Are",
         "A new beginnings quote for a first apartment, a new job or a fresh year. Heavy white type on black, with a short serif paragraph to read up close.",
         "Black poster with the white headline Start where you are in a black frame, leaning on a white wall in window light."),
    ]),
    112: ("circle", [
        ("3d:T125-103", "bawah", "Funny office wall art", "Office", "Funny Office Wall Art: Sure, I'll Circle Back on That Never",
         "One big Sure in heavy black letters, then the punchline in small capitals. Dry office humor for a cubicle, a home desk or a meeting room.",
         "Cream poster with a large black word Sure and the line I'll circle back on that never, on a wooden bench with a coffee cup, a white vase and a straw hat."),
        ("circle-back-never" + S + ".webp", "penuh", "", "Office", "Office Humor Poster for a Home Desk or Break Room",
         "For everyone who has read one circle back email too many. A funny typography poster in black on warm cream that still looks good on the wall.",
         "Close view of a cream poster with the large black word Sure and a small punchline, hanging on a pale plaster wall.", DINDING),
        ("3d:T125-13", "atas", "Coworker gift idea", "Office", "Coworker Leaving Gift Idea: Funny Circle Back Print",
         "A small joke for a coworker who is leaving, a new manager or a work friend. The digital file can be printed the same day.",
         "Large cream poster reading Sure, I'll circle back on that never, in an oak frame leaning on a white panelled wall beside pink flowers."),
    ]),
    91: ("hope", [
        ("3d:T100-53", "bawah", "Hope quote wall art", "Motivation", "Hope Quote Wall Art for a Bedroom or Reading Corner",
         "Hope is a small light you carry. A gentle quote in script and spaced capitals for a bedroom wall, a reading nook or a quiet corner.",
         "White poster with the word Hope in script and lines of spaced black capitals, in an oak frame on a wooden floor beside a sideboard with clay vases."),
        ("hope-is-a-small-light" + S + "-8-1.webp", "penuh", "", "Motivation", "Inspirational Quote Print: Hope Is a Small Light",
         "On the darkest days it is enough to show you the next step. An inspirational quote print for a friend who is having a hard season, or for yourself.",
         "Close view of a white poster with the quote Hope is a small light you carry, in an oak frame leaning on a white wall in window light.", LANTAI),
        ("3d:T125-13", "atas", "Above bed wall art", "Motivation", "Above Bed Wall Art: Script Hope Poster in Black and White",
         "Soft script at the top and bottom, clean capitals in between. Bedroom quote wall art that stays calm above a bed or on a dresser.",
         "Large white poster with script and capital lettering reading Hope is a small light, in an oak frame leaning on a white panelled wall beside pink flowers."),
    ]),
    70: ("courage", [
        ("3d:T125-103", "bawah", "Courage definition print", "Motivation", "Courage Definition Print in Warm Cream and Black",
         "The quiet choice to move forward while your hands are still shaking. A dictionary-style definition print for a bedroom, office or entry.",
         "Cream poster with the word Courage in serif capitals over light script and a dictionary definition, on a wooden bench with a coffee cup, a white vase and a straw hat."),
        ("courage-definition" + S + ".webp", "penuh", "", "Office", "Dictionary Style Wall Art: Courage Definition Poster",
         "Definition wall art on a warm cream background, with serif capitals and a light script behind them. A calm piece for an office or living room.",
         "Close view of a cream Courage definition poster in a thin oak frame, leaning on a white panelled wall.", SOFA),
        ("3d:T300-17", "atas", "Hallway wall art", "Motivation", "Hallway Wall Art Idea: Courage Definition in Serif Type",
         "Courage is deciding that something else matters more. An inspirational definition print to walk past every morning, in cream and soft black.",
         "Cream Courage definition poster in an oak frame, leaning on a sunny yellow wall beside a long cream curtain."),
    ]),
    49: ("future", [
        ("3d:T240-44-a", "bawah", "Gym motivation poster", "Gym", "Gym Motivation Poster: Do It for Future You",
         "Heavy white letters on black for the wall you look at before a workout. Motivational wall art for a home gym, with a short paragraph to read up close.",
         "Black poster with the white headline Do it for future you in a walnut frame, on a white shelf in soft window light."),
        ("do-it-for-future-you" + S + "-8.webp", "penuh", "", "Motivation", "Study Motivation Wall Art in Bold Black and White",
         "Do it for future you: the early night, the saved dollar, one more page. Study motivation wall art for a dorm room, desk or bedroom.",
         "Close view of a black poster with the white headline Do it for future you, in a dark wood frame against a concrete wall.", KONKRIT),
        ("3d:T125-91", "atas", "Quote print for your desk", "Motivation", "Do It for Future You Quote Print for a Desk or Bedroom",
         "Every choice today is a gift or a bill for the person you will be next year. A black and white quote poster for goals that take time.",
         "Black poster with the white headline Do it for future you in an oak frame, leaning on a tufted cream sofa in a bright room."),
    ]),
    28: ("luck", [
        ("3d:T100-74", "bawah", "Home gym motivation", "Gym", "It's Not Luck Poster: Home Gym Motivation in Black",
         "It's not luck. It's the work you do when no one is watching. A black gym poster with wide white capitals for a home gym or locker room.",
         "Black poster with white capitals reading It's not luck, it's the work you do when no one is watching, in a black frame leaning on a white wall in window light."),
        ("its-not-luck" + S + "-4.webp", "penuh", "", "Gym", "Workout Room Wall Art: The Work No One Is Watching",
         "Five lines of spaced white capitals on black. Motivational wall art for early training sessions, long study nights and quiet hours at a desk.",
         "Close view of a black poster with five lines of spaced white capitals, hanging on a pale plaster wall.", DINDING),
        ("3d:T125-76", "atas", "Office motivation print", "Motivation", "Office Motivation Print: It's Not Luck, It's the Work",
         "Motivational quotes for an office wall do not have to be loud. White letters on black, simple enough for a living room or a workspace.",
         "Black poster with white capitals reading It's not luck, on a wooden floor between a green plant, a black floor lamp and a light gray armchair."),
    ]),
}

SLUG = {175: "show-up-early-manifesto", 154: "ambition-definition", 133: "start-where-you-are", 112: "circle-back-never",
        91: "hope-is-a-small-light", 70: "courage-definition", 49: "do-it-for-future-you", 28: "its-not-luck"}
