"""Standard Lettering v1: Kad Gaya (langkah 1), Spesifikasi Teks (langkah 2) dan pembina prompt (langkah 3).

5 kad daripada upload pengguna 25 Nov 2026 (design orang lain = rujukan gaya sahaja; ayat, susun atur tepat,
tandatangan dan logo tidak disalin). Setiap ciri = pasangan semakan QC (BM, ya / tidak) + frasa prompt (EN).
Peraturan v1 (keputusan pengguna 26 Nov 2026): AI jana HITAM PUTIH dahulu (dakwat putih atas latar hitam).
Warna C diletak oleh skrip kemasan selepas QC ejaan, ayat dan gaya lulus. Mod lalai pembina = "hp".
Mod "warna" (nama warna dalam prompt) dikekalkan hanya untuk mengulang ujian lama (prompts.json, AI Image Test 2).

Guna: python3 kad.py prompts_hp.json          -> prompt hitam putih (lalai) + semakan automatik
      python3 kad.py prompts.json warna       -> prompt berwarna lama (pembina v1.0)
"""
import json
import re
import sys

VERSI_PEMBINA = "v1.1"
TAIL = ("No other text, no letters except the quoted words, no signature, no watermark, no logo, "
        "no frame, no border, no mockup, flat graphic artwork.")

# Langkah 2: Spesifikasi Teks. Ayat sama untuk semua kad (seragam). Baris: (teks, peranan).
AYAT = {
    "P": dict(nama="pendek", laluan=1, ayat="Brave Hearts Begin Again",
              baris=[("Brave", "sokongan"), ("Hearts", "utama"), ("Begin", "sokongan"), ("Again", "utama")]),
    "D": dict(nama="sederhana", laluan=2, ayat="Every Small Step Builds a Bolder You",
              baris=[("Every Small", "sokongan"), ("Step", "utama"), ("Builds a", "penyambung"),
                     ("Bolder", "utama"), ("You", "sokongan")]),
    "L": dict(nama="panjang", laluan=3, ayat="Keep Showing Up on Hard Days Because Better Mornings Are Coming",
              baris=[("Keep Showing Up", "utama"), ("on hard days", "sokongan"), ("because", "penyambung"),
                     ("Better Mornings", "utama"), ("are coming", "penyambung")]),
    # 26 Nov 2026: ayat baharu untuk kad K3 (dipilih pengguna); hanya dijana dengan K3 (id K3W).
    "W": dict(nama="sederhana", laluan=2, ayat="Winners Act While Others Wait",
              baris=[("Winners", "utama"), ("Act", "sokongan"), ("While", "penyambung"), ("Others", "sokongan"),
                     ("Wait", "utama")]),
    # 26 Nov 2026: ayat dipilih Claude (pengguna serah pilihan) untuk ujian 6 model pada kad K3 (id K3H).
    # Kesukaran: 5 perkataan, 1 perkataan 7+ huruf (Patience, dijadikan utama), tiada perkataan berulang.
    "H": dict(nama="sederhana", laluan=2, ayat="Patience Builds What Hurry Breaks",
              baris=[("Patience", "utama"), ("Builds", "sokongan"), ("What", "penyambung"), ("Hurry", "sokongan"),
                     ("Breaks", "utama")]),
    # 26 Nov 2026 (malam): tiga ayat baharu untuk ujian v1.2 pada tiga gambar upload; cadangan Claude, diluluskan
    # pengguna. Setiap ayat dijana dengan SATU kad sahaja: K (K3, id K3K), M (K7, id K7M), G (K8, id K8G).
    "K": dict(nama="sederhana", laluan=2, ayat="Kindness Stays After Words Fade",
              baris=[("Kindness", "utama"), ("Stays", "sokongan"), ("After", "penyambung"), ("Words", "sokongan"),
                     ("Fade", "utama")]),
    "M": dict(nama="pendek", laluan=1, ayat="Make Room for Wonder",
              baris=[("Make", "sokongan"), ("Room", "utama"), ("for", "penyambung"), ("Wonder", "utama")]),
    "G": dict(nama="sederhana", laluan=2, ayat="Keep Going You Are Almost There",
              baris=[("Keep Going", "sokongan"), ("You Are", "penyambung"), ("Almost", "utama"), ("There", "sokongan")]),
    # Kitaran QC pusingan 1 (26 Nov 2026), MOSS x K8 sahaja: 'ALMOST' salah eja pada 3/3 seed. Ubahan tunggal ikut
    # jadual kitaran QC: tukar peranan perkataan itu (Almost: utama -> sokongan; There: sokongan -> utama). Ayat sama.
    # Keputusan: TIDAK berjaya ('ALMiST' 3/3). Disimpan sebagai rekod imej raw/v12-cpu-p1/moss sahaja.
    "J": dict(nama="sederhana", laluan=2, ayat="Keep Going You Are Almost There",
              baris=[("Keep Going", "sokongan"), ("You Are", "penyambung"), ("Almost", "sokongan"), ("There", "utama")]),
    # 27 Nov 2026: enam ayat baharu untuk ujian v1.2 pada enam gambar upload (IMG_5845, 5846, 5840, 5792, 5793, 5764);
    # dipilih Claude (pengguna serah pilihan). Setiap ayat dijana dengan SATU kad sahaja: a (K20), b (K21), c (K22),
    # e (K2), f (K23), q (K4). 28 Nov 2026: kad K9-K12 dan ayat A-Q ditukar nama (K20-K23, huruf kecil) kerana
    # sesi lain memakai K9-K13 dan huruf ayat yang sama untuk gambar lain. Ayat rujukan tidak disalin.
    "a": dict(nama="sederhana", laluan=2, ayat="Strong Moms Raise Brave Kids",
              baris=[("Strong", "sokongan"), ("Moms", "utama"), ("Raise", "utama"), ("Brave Kids", "sokongan")]),
    "b": dict(nama="sederhana", laluan=2, ayat="Every Single Day Spreading Kindness Teacher Life",
              baris=[("Every Single Day", "penyambung"), ("Spreading", "sokongan"), ("Kindness", "utama"),
                     ("Teacher Life", "penyambung")]),
    "c": dict(nama="pendek", laluan=1, ayat="Trust Your Timing",
              baris=[("Trust", "utama"), ("Your", "sokongan"), ("Timing", "utama")]),
    "e": dict(nama="pendek", laluan=1, ayat="Comfort Zones Kill Dreams",
              baris=[("Comfort", "sokongan"), ("Zones", "sokongan"), ("Kill", "sokongan"), ("Dreams", "utama")]),
    "f": dict(nama="sederhana", laluan=2, ayat="Build Your Habits Not Your Excuses",
              baris=[("Build Your", "sokongan"), ("Habits", "utama"), ("Not Your", "sokongan"), ("Excuses", "sokongan")]),
    "q": dict(nama="sederhana", laluan=2, ayat="Quiet Work Builds Loud Results",
              baris=[("Quiet Work", "sokongan"), ("Builds", "penyambung"), ("Loud", "utama"), ("Results", "utama")]),
    # 27 Nov 2026 (larian v1.2 kedua): empat gambar upload baharu (IMG_5810, IMG_5804, IMG_5796, IMG_5797), ayat
    # dipilih Claude (pengguna serah pilihan). Setiap ayat dijana dengan SATU kad: B (K9, id K9B), V (K10, id K10V),
    # N (K11, id K11N), Y (K12, id K12Y). Perkataan 7+ huruf: tiada (Steady 6). Tiada perkataan berulang dalam ayat.
    "B": dict(nama="pendek", laluan=1, ayat="Build It Daily",
              baris=[("Build", "utama"), ("It", "penyambung"), ("Daily", "utama")]),
    "V": dict(nama="pendek", laluan=1, ayat="Be Brave Do Good",
              baris=[("Be", "utama"), ("Brave", "sokongan"), ("Do", "utama"), ("Good", "sokongan")]),
    "N": dict(nama="sederhana", laluan=2, ayat="Begin Shaky. Grow Steady. Small steps add up.",
              baris=[("Begin", "utama"), ("Shaky.", "sokongan"), ("Grow", "utama"), ("Steady.", "utama"),
                     ("Small steps add up.", "penyambung")]),
    "Y": dict(nama="sederhana", laluan=2, ayat="Stay Humble. Let Your Growth Show.",
              baris=[("Stay", "utama"), ("Humble.", "utama"), ("Let Your", "penyambung"), ("Growth", "sokongan"),
                     ("Show.", "utama")]),
    # 27 Nov 2026 (petang): lima ayat baharu untuk lima gambar upload (IMG_5838, 5817, 5819, 5745, 5743); dipilih
    # Claude (pengguna serah pilihan). Setiap ayat dijana dengan SATU kad sahaja: X (K14, K14X), E (K15, K15E),
    # C (K16, K16C), Z (K17, K17Z), U (K18, K18U). Saringan 2a: ayat am, bukan lirik / petikan terkenal / jenama
    # (semakan Claude, bukan pengesahan undang-undang). Kesukaran ditulis pada setiap baris.
    # X: 5 perkataan, 0 perkataan 7+ huruf, tiada ulangan. 'Big' penyambung kerana kad meletak perkataan akhir dalam reben.
    "X": dict(nama="sederhana", laluan=2, ayat="Rest Well and Dream Big",
              baris=[("Rest", "utama"), ("Well", "sokongan"), ("and", "penyambung"), ("Dream", "utama"),
                     ("Big", "penyambung")]),
    # E: 8 perkataan (had laluan 2), 3 perkataan 7+ huruf (Explore, Curious), 'Be' berulang 2x (berisiko, dicatat).
    "E": dict(nama="sederhana", laluan=2, ayat="Learn Explore Create Share Be Curious Be Kind",
              baris=[("Learn", "utama"), ("Explore", "utama"), ("Create", "utama"), ("Share", "utama"),
                     ("Be Curious", "sokongan"), ("Be Kind", "sokongan")]),
    # C: 5 perkataan, 0 perkataan 7+ huruf; 'Coffee' ada huruf berganda (ff, ee): berisiko.
    "C": dict(nama="sederhana", laluan=2, ayat="Some Days Need Extra Coffee",
              baris=[("Some Days", "sokongan"), ("Need", "penyambung"), ("Extra", "utama"), ("Coffee", "utama")]),
    # Z: 4 perkataan, laluan 1 (2 seed), tiada ulangan.
    "Z": dict(nama="pendek", laluan=1, ayat="Small Wins Still Count",
              baris=[("Small", "sokongan"), ("Wins", "utama"), ("Still", "sokongan"), ("Count", "utama")]),
    # U: 3 perkataan, laluan 1, satu tanda baca '!' (kad K18 memerlukannya); 1 perkataan 7 huruf (Sundays).
    # Calon pertama 'Chase the Sun!' gagal semakan 3.11 MOSS ('the' muncul dalam prosa kapsyen), jadi ditukar.
    "U": dict(nama="pendek", laluan=1, ayat="Sundays Feel Good!",
              baris=[("Sundays", "utama"), ("Feel", "penyambung"), ("Good!", "utama")]),
    # 28 Nov 2026: ayat ujian aliran v1.2 baharu (decode dahulu, QC banding). Saringan trademark belum dibuat.
    # 29 Nov 2026: ayat ujian enjin v1.2 pada IMG_5845 (perkataan lain daripada rujukan). Saringan trademark belum dibuat.
    "u": dict(nama="sederhana", laluan=2, ayat="Raising Tiny Humans Takes Real Courage",
              baris=[("Raising", "sokongan"), ("Tiny", "utama"), ("Humans", "utama"), ("Takes Real", "sokongan"),
                     ("Courage", "sokongan")]),
    # ID 't' (bukan 'T'): 'T' sudah dipakai hab untuk "Little Wins Build Brave Days" (ditukar semasa gabung, 28 Nov).
    # 29 Nov 2026: ujian enjin v1.2 pada IMG_5775 (kad K55), ayat dipilih pengguna. Saringan trademark: frasa umum, tiada tanda dagangan dikenal pasti (semakan Claude, bukti lemah).
    "d": dict(nama="sederhana", laluan=2, ayat="Dreams Work When You Hustle",
              baris=[("Dreams", "utama"), ("Work", "sokongan"), ("When", "penyambung"), ("You", "sokongan"),
                     ("Hustle", "utama")]),
    "t": dict(nama="pendek", laluan=1, ayat="Trust Your Pace",
              baris=[("Trust", "utama"), ("Your", "sokongan"), ("Pace", "utama")]),
    # 30 Nov 2026: ujian Enjin v1.3 pada IMG_5899 (kad K56), ayat cadangan Claude, diluluskan pengguna. 4 perkataan,
    # 0 perkataan 7+ huruf, tiada ulangan. Saringan trademark: frasa umum, tiada tanda dagangan dikenal pasti (bukti lemah).
    "w": dict(nama="pendek", laluan=1, ayat="Dream Big Work Hard",
              baris=[("Dream", "utama"), ("Big", "utama"), ("Work", "utama"), ("Hard", "utama")]),
    # 30 Nov 2026: ujian Enjin v1.3 pada IMG_5875 (kad K57), ayat dipilih Claude (pengguna serah pilihan). 6 perkataan
    # (laluan 2), 2 perkataan 7+ huruf (Waiting 7, Building 8), tiada ulangan; 'Stop' / 'Start' bermula 'St' (risiko kecil).
    # Kata dalam kotak = sokongan (peranan bekas kad K57). Saringan trademark: frasa umum, tiada tanda dagangan dikenal
    # pasti (semakan Claude, bukti lemah).
    "s": dict(nama="sederhana", laluan=2, ayat="Stop Waiting. Start Building Your Future.",
              baris=[("Stop", "utama"), ("Waiting.", "sokongan"), ("Start", "utama"), ("Building", "utama"),
                     ("Your", "utama"), ("Future.", "sokongan")]),
    # 30 Nov 2026: ujian Enjin v1.3 pada IMG_5775 (kad K55), ayat dipilih Claude atas arahan pengguna ("kamu sendiri
    # tentukan"). 5 perkataan (laluan 2), 0 perkataan 7+ huruf, tiada ulangan; susunan ikut rujukan: sans / skrip /
    # label / skrip / sans. Saringan trademark: frasa umum, tiada tanda dagangan dikenal pasti (semakan Claude, bukti lemah).
    "r": dict(nama="sederhana", laluan=2, ayat="Strong Minds Never Give Up",
              baris=[("Strong", "utama"), ("Minds", "sokongan"), ("Never", "penyambung"), ("Give", "sokongan"),
                     ("Up", "utama")]),
    # 30 Nov 2026: ujian Enjin v1.3 pada IMG_5891 (kad K58, stensil semburan), ayat dipilih Claude atas arahan pengguna
    # ("kamu sendiri tentukan"). 4 perkataan x 4 huruf (laluan 1, baris sama lebar seperti rujukan), tiada ulangan.
    # Saringan trademark: frasa umum, tiada tanda dagangan dikenal pasti (semakan Claude, bukti lemah).
    "v": dict(nama="pendek", laluan=1, ayat="Less Talk More Work",
              baris=[("Less", "utama"), ("Talk", "utama"), ("More", "utama"), ("Work", "utama")]),
    # 1 Dis 2026: K58 dibetulkan (decode zoom): ayat 'v' + tagline kecil (font kedua rujukan, teks jenama tidak disalin).
    # Saringan trademark: frasa umum, tiada tanda dagangan dikenal pasti (semakan Claude, bukti lemah).
    "x": dict(nama="pendek", laluan=1, ayat="Less Talk More Work Do It Daily",
              baris=[("Less", "utama"), ("Talk", "utama"), ("More", "utama"), ("Work", "utama"), ("Do It Daily", "penyambung")]),
    # 1 Dis 2026: Design v1.3 pada K58 (stensil semburan; upload pengguna IMG_5911/5898/5895/5896, siri sama IMG_5891),
    # ayat dipilih Claude atas arahan pengguna ("kamu sendiri tentukan"). Nada pengakuan + noktah seperti rujukan;
    # 5 perkataan (tiada perkataan 6+ huruf), tiada ulangan. Tanpa tagline: pembina laluan 1 melukisnya sebesar baris
    # utama (v13-k58b), dan teks jenama rujukan tidak disalin.
    # Saringan trademark: frasa umum, tiada tanda dagangan dikenal pasti (semakan Claude, bukti lemah).
    "o": dict(nama="pendek", laluan=1, ayat="I Chose Peace Over Noise.",
              baris=[("I Chose", "utama"), ("Peace Over", "utama"), ("Noise.", "utama")]),
    # 1 Dis 2026: Design v1.3 pada K61 (huruf cop kering + bingkai kurungan + anak panah; upload IMG_5743), ayat dipilih
    # Claude atas arahan pengguna ("kamu sendiri tentukan"). Bentuk sama dengan rujukan: kata utama / kata kecil di
    # hujung anak panah / kata utama + tanda seru; 3 perkataan pendek (3, 2, 3 huruf) supaya ejaan mudah dijaga.
    # Saringan trademark: frasa umum, tiada tanda dagangan dikenal pasti (semakan Claude, bukti lemah).
    "I": dict(nama="pendek", laluan=1, ayat="Joy Is Now!",
              baris=[("Joy", "utama"), ("Is", "penyambung"), ("Now!", "utama")]),
    # 1 Dis 2026: Design v1.3 pada K62 (lencana bulat: sans sempit melengkung atas + bawah, skrip berus di tengah; upload
    # IMG_5846), ayat dipilih Claude atas arahan pengguna ("kamu sendiri tentukan"). Bentuk sama dengan rujukan: baris atas
    # melengkung / skrip kecil / skrip besar / hashtag melengkung bawah; kata utama 5 huruf supaya ejaan mudah dijaga.
    # Saringan trademark: frasa umum, tiada tanda dagangan dikenal pasti (semakan Claude, bukti lemah).
    "l": dict(nama="sederhana", laluan=2, ayat="Every Shift & Every Day Caring with Heart #CARE TEAM",
              baris=[("EVERY SHIFT & EVERY DAY", "sokongan"), ("Caring with", "penyambung"), ("Heart", "utama"),
                     ("#CARE TEAM", "sokongan")]),
    # 1 Dis 2026: Design v1.3 pada K63 (sans pekat lusuh + jalur berus; upload IMG_5776), ayat dipilih Claude atas arahan
    # pengguna ("kamu sendiri tentukan"). Bentuk ikut rujukan: kata besar atas / kata dalam jalur / kata kecil / kata
    # besar bawah; 6 perkataan (laluan 2), tiada perkataan 7+ huruf, tiada ulangan. Ayat rujukan dan baris kaki tidak disalin.
    # Saringan trademark: frasa umum, tiada tanda dagangan dikenal pasti (semakan Claude, bukti lemah).
    # 2 Dis 2026 (gabung cawangan, keputusan pengguna): kunci asal "l" bertembung dengan K62l; dipindah ke "2" (K63l -> K632).
    "2": dict(nama="sederhana", laluan=2, ayat="Rise Up and Own Your Day",
              baris=[("Rise", "utama"), ("Up And", "sokongan"), ("Own Your", "penyambung"), ("Day", "utama")]),
    # 1 Dis 2026: Design v1.3 pada K64 (skrip tebal bertaut + swash; upload IMG_5818), ayat dipilih Claude atas arahan
    # pengguna ("kamu sendiri tentukan"). Bentuk ikut rujukan (The / kata besar / You + kata / The / kata + You / kata
    # besar), 4 baris (baris 'The' sahaja ditolak semakan 3.11 MOSS: sama dengan perkataan prompt), 8 perkataan, tiada perkataan lebih 4 huruf supaya ejaan skrip mudah dijaga. Ayat rujukan tidak disalin.
    # Kunci "1": semua huruf a-z / A-Z sudah dipakai di cawangan lain. Saringan trademark: frasa umum, tiada tanda
    # dagangan dikenal pasti (semakan Claude, bukti lemah).
    "1": dict(nama="sederhana", laluan=2, ayat="The Less You Fear the More You Live",
              baris=[("The Less", "utama"), ("You Fear", "sokongan"), ("The More", "utama"), ("You Live", "sokongan")]),
    # 23 Dis 2026: K65 (skrip tebal licin + caps kecil + ekor swash; upload IMG_5778a). "3" = ayat rujukan, UJIAN KEMIRIPAN
    # sahaja (bukan untuk dijual); "4" = ayat sendiri, bentuk sama (kecil / besar / kecil / besar), dipilih Claude: huruf
    # awal B dan F serta ekor y memberi tempat kepada swash. Saringan trademark: frasa umum (semakan Claude, bukti lemah).
    "3": dict(nama="pendek", laluan=1, ayat="Stay Hungry Stay Foolish",
              baris=[("Stay", "penyambung"), ("Hungry", "utama"), ("Stay", "penyambung"), ("Foolish", "utama")]),
    "4": dict(nama="pendek", laluan=1, ayat="Dream Boldly Live Fully",
              baris=[("Dream", "penyambung"), ("Boldly", "utama"), ("Live", "penyambung"), ("Fully", "utama")]),
    # 23 Dis 2026 (pusingan 2 K65, pengguna: "2.ya"): tiga ayat sendiri, bentuk sama (kecil / besar / kecil / besar), kata besar
    # berakhir "y" untuk ekor swash. Saringan 2a: carian web frasa tepat, tiada padanan (bukan carian pangkalan data USPTO).
    "5": dict(nama="pendek", laluan=1, ayat="Begin Bravely Finish Proudly",
              baris=[("Begin", "penyambung"), ("Bravely", "utama"), ("Finish", "penyambung"), ("Proudly", "utama")]),
    "6": dict(nama="pendek", laluan=1, ayat="Work Quietly Grow Boldly",
              baris=[("Work", "penyambung"), ("Quietly", "utama"), ("Grow", "penyambung"), ("Boldly", "utama")]),
    "7": dict(nama="pendek", laluan=1, ayat="Rise Gently Shine Brightly",
              baris=[("Rise", "penyambung"), ("Gently", "utama"), ("Shine", "penyambung"), ("Brightly", "utama")]),
    # 24 Dis 2026 (seed SD049, pengguna: "jadikan seed baru"; peraturan seed: 6 mockup = 6 ayat): dua ayat sendiri lagi, bentuk
    # sama. Saringan 2a: carian web frasa tepat, tiada padanan (bukan carian pangkalan data USPTO).
    "8": dict(nama="pendek", laluan=1, ayat="Speak Kindly Listen Deeply",
              baris=[("Speak", "penyambung"), ("Kindly", "utama"), ("Listen", "penyambung"), ("Deeply", "utama")]),
    "9": dict(nama="pendek", laluan=1, ayat="Start Simply Dream Wildly",
              baris=[("Start", "penyambung"), ("Simply", "utama"), ("Dream", "penyambung"), ("Wildly", "utama")]),
    # 30 Nov 2026: ujian Enjin v1.3 pada IMG_5884 (kad K59; dalam sesi focused-hamilton = kad K57, ayat 's'; dinomborkan
    # semula 1 Dis 2026 bila cawangan digabung, kerana K57 = IMG_5875). Ayat dipilih Claude atas arahan pengguna. 4 perkataan,
    # 0 perkataan 7+ huruf, tiada ulangan. Saringan trademark: frasa umum, tiada tanda dagangan dikenal pasti (bukti lemah).
    "y": dict(nama="pendek", laluan=1, ayat="Work Hard Stay Humble",
              baris=[("Work", "sokongan"), ("Hard", "utama"), ("Stay", "sokongan"), ("Humble", "utama")]),
    # 30 Nov 2026: Enjin v1.3 pada IMG_5757 (kad K60; dalam sesi nifty-hamilton = kad K57, ayat 'r'; dinomborkan semula
    # 1 Dis 2026). Ayat dipilih Claude atas arahan pengguna ("kamu sendiri tentukan"). 8 perkataan, 0 perkataan 7+ huruf,
    # tiada ulangan. Saringan trademark: frasa umum, tiada tanda dagangan dikenal pasti (bukti lemah).
    "z": dict(nama="sederhana", laluan=2, ayat="Train Hard, Rest Well. Stay Strong, Never Quit.",
              baris=[("Train", "utama"), ("Hard,", "utama"), ("Rest Well.", "sokongan"), ("Stay", "utama"),
                     ("Strong,", "utama"), ("Never Quit.", "sokongan")]),
}

# Langkah 1: Kad Gaya. huruf[peranan] = (kes, frasa bentuk huruf, nama warna untuk prompt)
KAD = {
    "K1": dict(
        nama="Skrip swash tebal bertaut (putih atas hitam)", ref="IMG_5818", snc="S007 + C003 (didaftar 26 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=14, tekstur="grain halus", julat="4-8 perkataan",
        warna=dict(latar=("hitam", "#0c0c0c", "black"), dakwat=[("putih", "#f2f2ee", "white")]),
        medium="Bold hand-lettered script typography poster, portrait.",
        latar="Solid black background with a very subtle fine fabric grain.",
        susunan=("All words are stacked into one tight egg-shaped oval lockup in the center; lines interlock and slant to the right."),
        huruf={"utama": ("title", "very large heavy connected brush script with big looping capitals", "white"),
               "sokongan": ("title", "large heavy connected brush script", "white"),
               "penyambung": ("lower", "small heavy brush script", "white")},
        hierarki="Small words sit in the gaps between the large words.",
        hiasan="Thick curling swash tails fill the empty spaces around the oval; soft dark shadow under the strokes.",
        margin="Wide empty black margins.",
        larangan="White on black only, no other colors, no outline.",
        risiko=["swash boleh jadi huruf rawak", "skrip Huruf Awal: kadar salah ejaan lebih tinggi"],
        jangan_salin=["ayat The smarter you get the less you speak", "susunan baris tepat rujukan"],
        qc=[("Semua perkataan dalam skrip berus tebal bersambung", True),
            ("Keseluruhan teks membentuk satu blok bujur (oval)", True),
            ("Ekor swash bergulung keluar daripada huruf dan mengisi ruang kosong", True),
            ("Perkataan kecil diselit di celah perkataan besar", False),
            ("Putih satu warna atas hitam", False),
            ("Huruf condong ke kanan", False),
            ("Baris rapat dan bertindih / bertaut", False),
            ("Bayang lembut di bawah garisan huruf", False)]),
    "K2": dict(
        nama="Blok sans pekat lusuh + jalur kuning", ref="IMG_5792", snc="S008 + C007 (didaftar 26 Nov 2026)",
        kelas="F2", dakwat=3, ruang_tepi=8, tekstur="grunge lusuh sederhana", julat="3-8 perkataan",
        peta_warna=dict(utama=1, sokongan=0, penyambung=0, hiasan=1),   # kotak kuning, huruf putih, jalur atas kuning
        skrip_kemasan=["SK07", "SK06"],
        warna=dict(latar=("hitam", "#0a0a0a", "black"),
                   dakwat=[("putih lusuh", "#ecebe6", "white"), ("kuning mustard", "#e0a526", "mustard yellow"),
                           ("hitam atas kuning", "#0a0a0a", "black")]),
        medium="Bold distressed typographic quote poster, portrait.",
        latar="Solid black background.",
        susunan="A thin mustard yellow bar across the top; below it every line is stretched to the same full width, forming one tight justified block.",
        huruf={"utama": ("upper", "heavy condensed bold sans-serif capitals in black inside a full-width solid mustard yellow box", "black"),
               "sokongan": ("upper", "heavy condensed bold sans-serif capitals", "white"),
               "penyambung": ("upper", "heavy condensed bold sans-serif capitals", "white")},
        hierarki="All lines share the same width, so shorter lines have taller letters.",
        hiasan="No icons, no illustrations.",
        margin="Moderate black margins on all sides.",
        larangan="Gritty grunge texture on the white letters and yellow boxes. Only white, mustard yellow and black. No outline, no shadow.",
        risiko=["perkataan dalam jalur kuning boleh jadi putih, bukan hitam"],
        jangan_salin=["ayat Sometimes later becomes never", "noktah besar selepas perkataan akhir"],
        qc=[("Semua huruf besar sans pekat sempit", True),
            ("Setiap baris sama lebar (blok rata kiri-kanan)", True),
            ("Perkataan utama hitam dalam kotak kuning penuh lebar", True),
            ("Tekstur lusuh grunge pada putih dan kuning", False),
            ("Jalur kuning nipis di bahagian atas", False),
            ("Tiada condong atau lengkung", False),
            ("Jarak baris rapat", False),
            ("Hanya putih, kuning dan hitam", False)]),
    "K3": dict(
        nama="Campuran sans kuning + skrip putih + label", ref="IMG_5775", snc="S009 + C008 (didaftar 26 Nov 2026)",
        versi="v1.2 (26 Nov 2026: kajian semula IMG_5775, diluluskan pengguna)",
        kelas="F1", dakwat=3, ruang_tepi=15, tekstur="tiada", julat="4-8 perkataan",
        warna=dict(latar=("hitam", "#0b0b0b", "black"),
                   dakwat=[("kuning keemasan", "#f5b51c", "golden yellow"), ("putih", "#f7f7f5", "white"),
                           ("kelabu bayang cerah", "#b2b3b5", "light gray")]),
        # 27 Nov 2026: kelabu bayang diukur SK08 --ukur pada IMG_5775 (#b2b3b5). Sebelum itu #3a3a3a "di bawah /
        # kanan skrip" = tekaan tanpa ukuran; gambar upload menunjukkan kelabu CERAH di DALAM huruf.
        kemasan=("Bayang 3D dalam huruf: bahagian bawah setiap strok skrip putih berwarna kelabu cerah (SK08); "
                 "AI tidak menjananya. Warna ikut peranan oleh SK07."),
        peta_warna=dict(utama=0, sokongan=1, penyambung=0, hiasan=0, bayang=2),   # peranan -> nombor dakwat (SK07)
        skrip_kemasan=["SK07", "SK08", "SK06"],
        medium="Modern mixed-font hand-lettering quote poster, flat vector, portrait.",
        latar="Solid black background.",
        susunan=("One tight centered block of lines alternating two lettering styles; lines touch and slightly "
                 "overlap; the whole block is tilted slightly so every line rises to the right."),
        huruf={"utama": ("upper", "huge heavy condensed bold sans-serif capitals", "golden yellow"),
               "sokongan": ("title", "large bold flowing brush script, big looping capitals, with a dark gray "
                                     "drop shadow", "white"),
               "penyambung": ("upper", "small bold sans-serif capitals in black inside a small golden yellow "
                                       "rectangular label", "black")},
        hierarki="Sans lines frame the top and the bottom; the bottom line is the tallest; the label is small.",
        hiasan="Three short golden yellow sparkle strokes on each side of the label line.",
        margin="Wide black margins.",
        larangan="Only golden yellow, white, dark gray and black. No gradient, no texture.",
        risiko=["label berteks boleh menambah huruf rawak", "warna bertukar antara peranan",
                "baris bertindih boleh menutup huruf", "blok condong boleh memotong huruf di tepi"],
        jangan_salin=["ayat Success grows where excuses end", "susunan perkataan rujukan (kata kerja + WHERE)"],
        qc=[("Sans tebal huruf besar di baris atas dan baris bawah mengapit baris skrip", True),
            ("Perkataan penyambung dalam label kotak kecil, huruf gelap atas kotak", True),
            ("Baris tengah skrip berus tebal bersambung, huruf awal besar bergelung", True),
            ("Kontras saiz kuat; baris sans bawah paling besar", False),
            ("Seluruh blok condong naik ke kanan", False),
            ("Baris rapat, bersentuh atau bertindih sedikit", False),
            ("Garis percikan kecil di sisi kiri dan kanan baris label", False),
            ("Latar hitam rata, tiada tekstur, ruang tepi luas", False)]),
    "K3_lama": dict(  # v1.0 (26 Nov 2026) disimpan untuk mengulang ujian lama sahaja
        nama="Campuran sans kuning + skrip putih + label (v1.0)", ref="IMG_5775", snc="S009 + C008",
        kelas="F1", dakwat=3, ruang_tepi=12, tekstur="tiada", julat="4-8 perkataan",
        warna=dict(latar=("hitam", "#0b0b0b", "black"),
                   dakwat=[("kuning keemasan", "#f5b51c", "golden yellow"), ("putih", "#f7f7f5", "white"),
                           ("kelabu bayang", "#3a3a3a", "dark gray")]),
        medium="Modern mixed-font hand-lettering quote poster, flat vector, portrait.",
        latar="Solid black background.",
        susunan="Centered stacked lines of different sizes, alternating between two lettering styles; the top line is gently arched.",
        huruf={"utama": ("upper", "huge heavy rounded bold sans-serif capitals", "golden yellow"),
               "sokongan": ("title", "large bold brush script with a dark gray drop shadow", "white"),
               "penyambung": ("upper", "small bold sans-serif capitals in black inside a small golden yellow "
                                       "rectangular label", "black")},
        hierarki="Strong size contrast: sans lines biggest, script lines large, labels small.",
        hiasan="A few short golden yellow sparkle strokes beside the top line and next to one script word.",
        margin="Generous black margins.",
        larangan="Only golden yellow, white, dark gray and black. No gradient, no texture.",
        risiko=["label berteks boleh menambah huruf rawak", "warna bertukar antara peranan"],
        jangan_salin=["ayat Success grows where excuses end"],
        qc=[("Baris berselang: sans tebal kuning dan skrip putih", True),
            ("Perkataan penyambung dalam label kotak kuning kecil", True),
            ("Kontras saiz kuat antara baris", True),
            ("Skrip putih ada bayang gelap", False),
            ("Garis percikan kecil kuning di sisi", False),
            ("Baris atas sans sedikit melengkung", False),
            ("Latar hitam rata, tiada tekstur", False),
            ("Maksimum 3 warna dakwat", False)]),
    "K4": dict(
        nama="Serif vintaj dekoratif + hiasan bertitik (krim atas hitam)", ref="IMG_5764", snc="S010; warna hampir C002 (didaftar 26 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=12, tekstur="lusuh cetakan", julat="4-12 perkataan",
        warna=dict(latar=("hitam arang", "#1b1918", "charcoal black"), dakwat=[("krim", "#eadfcb", "cream")]),
        medium="Vintage Victorian hand-lettered typographic poster, portrait.",
        latar="Solid charcoal black background with tiny scattered cream specks.",
        susunan=("A tall centered column of lines; lines are separated by thin ornamental rules made of "
                 "dotted lines and small curled scrolls."),
        huruf={"utama": ("upper", "very large decorative vintage serif capitals with an oversized first letter "
                                  "and slightly playful letter heights", "cream"),
               "sokongan": ("upper", "medium decorative vintage serif capitals", "cream"),
               "penyambung": ("upper", "small serif capitals tucked between the ornamental rules", "cream")},
        hierarki="Main lines are much larger than the small connecting words.",
        hiasan="Symmetrical Victorian flourish ornaments above the top line and below the bottom line.",
        margin="Wide empty margins.",
        larangan="Worn distressed print texture on the letters. Cream on black only, one ink color.",
        risiko=["model meniru logo / tandatangan di bawah", "huruf awal besar boleh tersalah eja"],
        jangan_salin=["logo landasan besi dan nama jenama di bawah", "tanda (R)", "ayat rujukan"],
        qc=[("Serif vintaj dekoratif huruf besar", True),
            ("Baris dipisah garis hiasan bertitik dan gulungan", True),
            ("Hiasan flourish simetri di atas dan di bawah", True),
            ("Huruf pertama perkataan utama lebih besar", False),
            ("Tekstur lusuh pada huruf", False),
            ("Satu warna krim atas hitam", False),
            ("Percikan titik kecil di latar", False),
            ("Lajur tegak di tengah", False)]),
    "K5": dict(
        nama="Blok huruf tangan lusuh (S005)", ref="IMG_5730", snc="S005 sedia ada (rujukan sama); kad ditambah",
        kelas="F2", dakwat=1, ruang_tepi=10, tekstur="kapur lusuh", julat="3-8 perkataan",
        warna=dict(latar=("hitam", "#0a0a0a", "black"), dakwat=[("putih pudar", "#f1f2ed", "white")]),
        medium="Hand-drawn typographic quote poster, portrait.",
        latar="Solid black background.",
        susunan=("The lines form one tight rectangular block; every line is stretched to the same width and the "
                 "letters of neighbouring lines touch and interlock."),
        huruf={"utama": ("upper", "chunky bold hand-drawn capitals with a bouncy uneven baseline", "white"),
               "sokongan": ("upper", "chunky bold hand-drawn capitals with a bouncy uneven baseline", "white"),
               "penyambung": ("lower", "smaller bouncy hand-drawn lowercase letters squeezed in", "white")},
        hierarki="Main lines are the largest; small lowercase words fill the gaps.",
        hiasan="Some letters end in long playful tails that hook under the next letters.",
        margin="Wide black margins.",
        larangan="Rough chalky distressed texture on the white letters. White on black only.",
        risiko=["huruf bertaut boleh menggabung perkataan"],
        jangan_salin=["ayat Catch your breath take your time"],
        qc=[("Huruf tangan tebal dengan garis dasar melantun", True),
            ("Baris sama lebar membentuk satu blok rapat", True),
            ("Huruf antara baris bersentuh / bertaut", True),
            ("Perkataan kecil huruf kecil diselit", False),
            ("Tekstur kapur lusuh", False),
            ("Putih satu warna atas hitam", False),
            ("Ekor huruf memanjang", False),
            ("Tiada hiasan lain", False)]),
    "K6": dict(
        nama="Skrip berus tirus + swash reben + bintik bintang (putih atas hitam)", ref="IMG_5734", snc="S011 + C003 (didaftar 26 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=10, tekstur="butir berus kering halus", julat="4-8 perkataan",
        warna=dict(latar=("hitam", "#0a0a0a", "black"), dakwat=[("putih", "#f4f4f0", "white")]),
        medium="Hand-lettered brush calligraphy poster, portrait.",
        latar="Solid black background with a few tiny white star dots.",
        susunan=("All lines are stacked into one tall centered block of equal-width lines that interlock and "
                 "rise slightly to the right."),
        huruf={"utama": ("title", "large flowing brush calligraphy script with thick downstrokes, thin "
                                  "upstrokes and looping capitals", "white"),
               "sokongan": ("title", "flowing connected brush script", "white"),
               "penyambung": ("lower", "small lowercase brush script", "white")},
        hierarki="Large words span the full block width; small words tuck in beside them.",
        hiasan=("Long ribbon-like swashes curl above the first line and below the last line; swash tails fill "
                "the gaps; dry-brush grain in the white strokes."),
        margin="Moderate black margins.",
        larangan="White on black only, no other colors, no outline.",
        risiko=["swash boleh dibaca sebagai huruf tambahan", "bintik bintang boleh jadi titik huruf rawak",
                "skrip huruf kecil bersambung: salah ejaan lebih tinggi"],
        jangan_salin=["ayat Master your mind master your life", "struktur ayat berulang", "susunan baris tepat rujukan"],
        qc=[("Skrip berus bersambung: garisan turun tebal, garisan naik halus", True),
            ("Semua baris membentuk satu blok tegak sama lebar di tengah", True),
            ("Swash panjang seperti reben di atas baris pertama dan di bawah baris akhir", True),
            ("Ekor swash keluar dari huruf akhir dan mengisi celah", False),
            ("Tekstur berus kering / butir dalam garisan putih", False),
            ("Bintik bintang putih kecil di latar", False),
            ("Huruf condong ke kanan, baris naik sedikit ke kanan", False),
            ("Putih satu warna atas hitam", False)]),
    # K7, K8: dibuat Claude 26 Nov 2026 (malam) daripada upload pengguna; diluluskan pengguna 27 Nov 2026.
    # Ruang tepi dan condong diukur skrip SK05.
    "K7": dict(
        nama="Skrip berus kontras + huruf kecil besar + swash bawah (krim atas hitam)", ref="IMG_5765",
        snc="S023-S031 + C009 (didaftar 27 Nov 2026)", versi="v1.0 (26 Nov 2026; diluluskan pengguna 27 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=6, tekstur="butir cetakan halus", julat="3-6 perkataan",
        warna=dict(latar=("hitam", "#0c0c0c", "black"), dakwat=[("krim", "#ece6d8", "white")]),
        medium="Hand-lettered script quote poster, portrait.",
        latar="Solid black background.",
        susunan=("All lines are stacked into one tight centered block; the lines nest closely and the whole block "
                 "rises clearly to the right."),
        huruf={"utama": ("title", "very large bold flowing brush script with thick and thin strokes and big swash capitals", "white"),
               "sokongan": ("title", "large bold flowing brush script with a swash capital", "white"),
               "penyambung": ("upper", "small bold sans-serif capitals with wide letter spacing", "white")},
        hierarki="Script words are large; the small capital words sit in the gaps between them.",
        hiasan="One long flourish swash sweeps under the last line; curled swash tails extend from the first and last letters.",
        margin="Moderate black margins.",
        larangan="Subtle fine print grain in the white letters. White on black only, no other colors, no outline.",
        risiko=["swash boleh dibaca sebagai huruf tambahan", "skrip bersambung: salah ejaan lebih tinggi",
                "perkataan kecil boleh hilang atau berulang"],
        jangan_salin=["enam ayat rujukan (Stay hungry stay foolish dan lain-lain)", "susunan baris tepat rujukan"],
        qc=[("Perkataan utama dalam skrip berus tebal bersambung, kontras tebal nipis", True),
            ("Perkataan penyambung dalam huruf besar kecil tanpa kait, jarak huruf lebar", True),
            ("Satu swash panjang di bawah baris akhir", True),
            ("Huruf awal besar dengan swash", False),
            ("Blok rapat di tengah, baris bersarang", False),
            ("Baris naik jelas ke kanan", False),
            ("Butir cetakan halus pada huruf", False),
            ("Satu warna cerah atas hitam", False)]),
    "K8": dict(
        nama="Berus marker melantun tebal + bintik latar (putih atas hitam)", ref="IMG_5735",
        snc="S032-S035 + C010 (didaftar 27 Nov 2026)", versi="v1.0 (26 Nov 2026; diluluskan pengguna 27 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=12, tekstur="tepi marker kering + butir latar", julat="4-7 perkataan",
        warna=dict(latar=("hitam arang", "#1f1f1f", "black"), dakwat=[("putih", "#f3f3f1", "white")]),
        medium="Hand-drawn brush lettering quote poster, portrait.",
        latar="Solid black background with a few small scattered white dots.",
        susunan=("All lines are stacked into one tight centered block; the lines sit close together and the whole "
                 "block tilts so each line rises to the right."),
        huruf={"utama": ("upper", "very large thick round brush-marker capitals with a bouncy uneven baseline", "white"),
               "sokongan": ("upper", "large thick round brush-marker capitals with a bouncy uneven baseline", "white"),
               "penyambung": ("lower", "smaller thick round brush-marker lowercase letters", "white")},
        hierarki="One word is clearly the largest; the small words tuck in tightly.",
        hiasan="No swashes, no icons.",
        margin="Wide empty black margins.",
        larangan="Slightly rough dry-marker edges on the white letters. White on black only, no other colors, no outline.",
        risiko=["huruf melantun boleh menukar huruf besar / kecil", "bintik latar boleh jadi titik huruf rawak",
                "baris rapat boleh menggabung perkataan"],
        jangan_salin=["ayat We'll make this dream come true", "susunan baris tepat rujukan"],
        qc=[("Huruf marker berus tebal, hujung bulat, satu ketebalan", True),
            ("Garis dasar melantun, saiz huruf tidak sekata", True),
            ("Satu perkataan paling besar di tengah blok", True),
            ("Blok rapat, baris hampir bersentuh", False),
            ("Seluruh blok condong naik ke kanan", False),
            ("Bintik putih kecil bertabur di latar", False),
            ("Tepi huruf sedikit kasar (marker kering)", False),
            ("Putih satu warna atas hitam, tiada swash", False)]),
    "K20": dict(
        nama="Skrip melantun + sans bulat pekat + hati bertabur (putih atas hitam)", ref="IMG_5845",
        snc="belum didaftar", versi="v1.0 (27 Nov 2026; diluluskan pengguna 27 Nov 2026)",
        kelas="F1", dakwat=1, ruang_tepi=4, tekstur="tiada", julat="4-7 perkataan",
        warna=dict(latar=("hitam", "#000000", "black"), dakwat=[("putih", "#ffffff", "white")]),
        medium="Playful hand-lettered quote poster, portrait.",
        latar="Solid black background with small white hearts scattered on both sides of the text.",
        susunan="All lines are stacked into one tight centered block; the lines sit close together and stay level.",
        huruf={"utama": ("upper", "huge heavy rounded bold sans-serif capitals", "white"),
               "sokongan": ("title", "large bold bouncy connected script with a looping capital", "white"),
               "penyambung": ("lower", "small bold bouncy connected script", "white")},
        hierarki="The capital words are the widest lines; the script lines are slightly narrower.",
        hiasan="Small white hearts are scattered on the left and right of the block, and one long swash tail sweeps under the last line.",
        margin="Narrow black margins at the sides, wider at the top and bottom.",
        larangan="Flat clean white on black only, no outline, no shadow, no texture.",
        risiko=["hati boleh jadi titik huruf i atau huruf rawak", "skrip bersambung: salah ejaan lebih tinggi",
                "huruf besar bulat boleh bercantum"],
        jangan_salin=["ayat Having a weird mom builds character", "titik i berbentuk hati", "susunan baris tepat rujukan"],
        qc=[("Perkataan utama dalam sans bulat pekat huruf besar", True),
            ("Perkataan sokongan dalam skrip melantun bersambung", True),
            ("Hati putih kecil bertabur di kiri dan kanan blok", True),
            ("Swash panjang di bawah baris akhir", False),
            ("Blok rapat di tengah, baris lurus", False),
            ("Baris huruf besar paling lebar", False),
            ("Rata bersih tanpa tekstur", False),
            ("Satu warna putih atas hitam", False)]),
    "K21": dict(
        nama="Lencana bulat: teks lengkung sans + skrip berus tengah + bintang (putih atas hitam)", ref="IMG_5846",
        snc="belum didaftar", versi="v1.0 (27 Nov 2026; diluluskan pengguna 27 Nov 2026)",
        kelas="F1", dakwat=1, ruang_tepi=8, tekstur="tiada", julat="5-8 perkataan",
        warna=dict(latar=("hitam", "#000000", "black"), dakwat=[("putih", "#ffffff", "white")]),
        medium="Round badge typography design, portrait.",
        latar="Solid black background.",
        susunan=("One round badge: the first line curves along the top of an invisible circle, the last line curves "
                 "along the bottom of the circle, and the middle lines sit straight in the center."),
        huruf={"utama": ("title", "huge flowing brush script with tall loops", "white"),
               "sokongan": ("title", "medium thin brush script", "white"),
               "penyambung": ("upper", "bold condensed sans-serif capitals following the curve", "white")},
        hierarki="The center script word is by far the largest; the curved lines are small.",
        hiasan="Small four-pointed sparkle stars are spaced around the inside of the circle, and two small hearts sit under the large word.",
        margin="Wide black margins around the round badge.",
        larangan="Flat clean white on black only, no outline, no circle line, no shadow.",
        risiko=["teks lengkung: ejaan dan jarak huruf mudah rosak", "bintang boleh jadi huruf rawak",
                "model boleh melukis garis bulatan"],
        jangan_salin=["ayat Today tomorrow and always / Making a difference / Healthcare squad", "logo dan teks SVG & PNG",
                      "tanda pagar"],
        qc=[("Baris pertama melengkung di atas, baris akhir melengkung di bawah", True),
            ("Perkataan utama skrip berus besar di tengah", True),
            ("Bintang empat bucu kecil di sekeliling", True),
            ("Teks lengkung dalam sans sempit huruf besar", False),
            ("Dua hati kecil di bawah perkataan utama", False),
            ("Tiada garis bulatan", False),
            ("Rata bersih tanpa tekstur", False),
            ("Satu warna putih atas hitam", False)]),
    "K22": dict(
        nama="Skrip berus tebal bertangga + swash ekor (putih atas hitam)", ref="IMG_5840",
        snc="belum didaftar", versi="v1.0 (27 Nov 2026; diluluskan pengguna 27 Nov 2026)",
        kelas="F1", dakwat=1, ruang_tepi=11, tekstur="tiada", julat="2-4 perkataan",
        warna=dict(latar=("hitam", "#111111", "black"), dakwat=[("putih", "#ffffff", "white")]),
        medium="Hand-lettered script quote poster, portrait.",
        latar="Solid black background.",
        susunan="Each word sits on its own line, stacked into one tight centered block; the lines interlock and rise slightly to the right.",
        huruf={"utama": ("title", "very large bold connected brush script with thick and thin strokes and a big looping capital", "white"),
               "sokongan": ("title", "large bold connected brush script with thick and thin strokes", "white"),
               "penyambung": ("lower", "medium bold connected brush script", "white")},
        hierarki="All words are similar in size; the first and last words are the widest.",
        hiasan="Long curled swash tails extend from the first letter and from the last letter, and one swash underlines the last word.",
        margin="Moderate black margins.",
        larangan="Flat clean white on black only, no outline, no shadow, no texture.",
        risiko=["swash boleh dibaca sebagai huruf tambahan", "skrip bersambung: salah ejaan lebih tinggi"],
        jangan_salin=["ayat Know your worth", "susunan baris tepat rujukan"],
        qc=[("Skrip berus tebal bersambung, kontras tebal nipis", True),
            ("Satu perkataan satu baris, baris bertaut", True),
            ("Swash ekor panjang pada huruf pertama dan akhir", True),
            ("Swash di bawah perkataan akhir", False),
            ("Blok naik sedikit ke kanan", False),
            ("Saiz perkataan hampir sama", False),
            ("Rata bersih tanpa tekstur", False),
            ("Satu warna putih atas hitam", False)]),
    "K23": dict(
        nama="Blok sans sempit pekat calar + satu perkataan gergasi (hitam atas koral)", ref="IMG_5793",
        snc="belum didaftar", versi="v1.0 (27 Nov 2026; diluluskan pengguna 27 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=15, tekstur="calar dan bintik lusuh kuat", julat="4-8 perkataan",
        warna=dict(latar=("koral", "#e06455", "coral red"), dakwat=[("hitam", "#0a0a0a", "black")]),
        medium="Bold distressed typographic quote poster, portrait.",
        latar="Solid black background.",
        susunan="One tight justified block: every line is stretched to the same full width and the lines almost touch.",
        huruf={"utama": ("upper", "gigantic ultra condensed heavy sans-serif capitals filling about half the block height", "white"),
               "sokongan": ("upper", "heavy condensed bold sans-serif capitals", "white"),
               "penyambung": ("upper", "heavy condensed bold sans-serif capitals", "white")},
        hierarki="All lines share the same width; the main word is far taller than every other line.",
        hiasan="No icons, no illustrations.",
        margin="Wide black margins on all sides.",
        larangan="Heavy scratched and speckled distressed texture on the letters, white on black only, no outline, no shadow.",
        risiko=["huruf sempit pekat boleh bercantum", "calar boleh dibaca sebagai huruf"],
        jangan_salin=["ayat Follow your plan not your mood", "tera air", "bingkai hitam di luar panel"],
        qc=[("Semua huruf besar sans sempit pekat", True),
            ("Setiap baris sama lebar (blok rata kiri-kanan)", True),
            ("Satu perkataan gergasi kira-kira separuh tinggi blok", True),
            ("Tekstur calar dan bintik lusuh pada huruf", False),
            ("Baris hampir bersentuh", False),
            ("Tiada condong", False),
            ("Ruang tepi lebar", False),
            ("Satu dakwat atas latar rata", False)]),
    # 27 Nov 2026: empat kad baharu daripada upload pengguna (larian v1.2 kedua). Dibuat Claude daripada gambar; pengguna
    # membenarkan jana tanpa menunggu kelulusan kad; keempat-empat diluluskan pengguna 28 Nov 2026. Semakan S&C (1b): tiada gaya sedia ada daripada gambar yang sama;
    # paling hampir S008 / K2 (blok sans pekat lusuh) tetapi K2 ada jalur atas + kotak penuh lebar, jadi kad baharu.
    # Kanvas rujukan 9:16 (IMG_5810, IMG_5804) dan 2:3 (IMG_5796, IMG_5797) -> potret 3:4: blok dikekalkan nisbahnya dan
    # dimuat dengan ruang tepi rujukan sebagai had paling kecil (ruang tepi sisi / atas-bawah ditukar ikut kanvas 3:4).
    "K9": dict(
        nama="Skrip berus tebal condong + garis bawah berus (putih atas hitam)", ref="IMG_5810",
        versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F1", dakwat=1, ruang_tepi=20, tekstur="tiada", julat="2-4 perkataan",
        warna=dict(latar=("teal", "#027588", "teal"), dakwat=[("oren", "#f7901e", "orange")]),
        medium="Hand-lettered brush script quote poster, portrait.",
        latar="Solid teal background.",
        susunan=("Three lines stacked in one tight centered block that rises clearly to the right; the lines nest "
                 "closely and overlap slightly."),
        huruf={"utama": ("title", "very large heavy connected brush script with thick strokes and a big looping capital", "orange"),
               "sokongan": ("lower", "large heavy connected brush script", "orange"),
               "penyambung": ("lower", "smaller heavy brush script", "orange")},
        hierarki="The two main words are large; the small word sits between them.",
        hiasan="One long tapered brush swash underlines the last line.",
        margin="Wide empty teal margins.",
        larangan="Flat solid orange strokes with a soft dark drop shadow. Only orange and teal, no outline.",
        risiko=["skrip bersambung: huruf boleh tertinggal atau bertambah", "garis bawah boleh dibaca sebagai huruf",
                "perkataan kecil boleh hilang"],
        jangan_salin=["ayat Make it happen", "garis silang huruf t yang dipanjangkan (ciri ayat rujukan)"],
        bayang="bayang lembut di luar huruf (drop shadow): TIDAK dijana (hitam putih); SK08 belum boleh (jenis luar)",
        qc=[("Skrip berus tebal bersambung, strok tebal hampir sekata", True),
            ("Seluruh blok condong naik ke kanan (kira-kira 15 darjah)", True),
            ("Satu garis bawah berus panjang tirus di bawah baris akhir", True),
            ("Huruf awal besar berlingkar pada perkataan pertama", False),
            ("Perkataan kecil di tengah lebih kecil daripada dua perkataan utama", False),
            ("Baris rapat dan sedikit bertindih", False),
            ("Tepi strok tajam, isi rata", False),
            ("Satu dakwat cerah atas latar gelap", False)]),
    "K10": dict(
        nama="Blok sans pekat sempit sama lebar + tekstur grunge (putih atas hitam)", ref="IMG_5804",
        versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=28, tekstur="grunge lusuh sederhana", julat="3-5 perkataan",
        warna=dict(latar=("hitam batu", "#121212", "black"), dakwat=[("kuning limau", "#d8e021", "lime yellow")]),
        medium="Bold distressed typographic quote poster, portrait.",
        latar="Solid black background.",
        susunan=("Four lines stacked in one tall narrow justified block in the center; every line is stretched to "
                 "exactly the same width, with tight even gaps."),
        huruf={"utama": ("upper", "huge heavy condensed bold sans-serif capitals", "lime yellow"),
               "sokongan": ("upper", "heavy condensed bold sans-serif capitals", "lime yellow"),
               "penyambung": ("upper", "heavy condensed bold sans-serif capitals", "lime yellow")},
        hierarki="All lines share the same width, so the short words are much taller than the long words.",
        hiasan="No icons, no illustrations.",
        margin="Wide empty black margins on the left and right.",
        larangan="Gritty grunge texture inside the letters. Only lime yellow and black. No outline, no shadow.",
        risiko=["perkataan pendek boleh dilebarkan sehingga huruf herot", "tekstur grunge boleh jadi bintik rawak",
                "baris boleh tidak sama lebar"],
        jangan_salin=["ayat Be more do more", "latar batu retak"],
        qc=[("Semua huruf besar sans pekat sempit", True),
            ("Setiap baris sama lebar (blok rata kiri-kanan)", True),
            ("Perkataan pendek jauh lebih tinggi daripada perkataan panjang", True),
            ("Blok sempit tinggi di tengah, ruang sisi lebar", False),
            ("Jarak baris rapat dan sekata", False),
            ("Tiada condong atau lengkung", False),
            ("Tiada panel atau kotak putih di sekeliling blok", True),  # ditambah 28 Nov 2026 (pengguna): ERNIE K10V s7, s123
            ("Tekstur lusuh grunge dalam huruf (oleh skrip)", False),
            ("Satu dakwat cerah atas latar gelap", False)]),
    "K11": dict(
        nama="Sans pekat besar + satu kata dalam kotak berus + baris kecil (hitam atas krim)", ref="IMG_5796",
        versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F1", dakwat=3, ruang_tepi=8, tekstur="tiada", julat="5-9 perkataan",
        peta_warna=dict(utama=0, sokongan=1, penyambung=0, hiasan=1),
        warna=dict(latar=("krim", "#f5f1e6", "cream"),
                   dakwat=[("hitam", "#141414", "black"), ("oren", "#f55f0a", "orange"), ("krim atas oren", "#f5f1e6", "cream")]),
        medium="Bold typographic quote poster, portrait.",
        latar="Solid cream background.",
        susunan=("Four huge lines stacked in one tight centered block that fills almost the full width, with a small "
                 "line of text centered below the block."),
        huruf={"utama": ("upper", "huge heavy bold sans-serif capitals", "black"),
               "sokongan": ("upper", "huge heavy bold cream sans-serif capitals inside a solid orange box with rough brush-painted edges", "cream"),
               "penyambung": ("asal", "small bold sans-serif letters in sentence case", "black")},
        hierarki="The four big lines are all the same height; the bottom line is very small.",
        hiasan="A short orange brush dash sits on each side of the small bottom line.",
        margin="Narrow cream margins.",
        larangan="Flat solid fills, crisp edges. Only black, orange and cream. No outline, no shadow, no texture.",
        risiko=["noktah boleh hilang atau bertambah", "baris kecil boleh salah eja (huruf kecil)",
                "perkataan dalam kotak boleh jadi warna salah"],
        jangan_salin=["ayat Start messy. Finish proud.", "baris kecil Your first draft counts."],
        qc=[("Huruf besar sans pekat sangat besar memenuhi lebar", True),
            ("Satu perkataan dalam kotak tepi berus kasar, huruf terbalik warna", True),
            ("Baris kecil di bawah blok dengan sengkang berus di kiri dan kanan", True),
            ("Noktah ikut Spesifikasi Teks", False),
            ("Empat baris besar sama tinggi, rapat", False),
            ("Tiada condong atau lengkung", False),
            ("Isi rata, tepi tajam", False),
            ("Hanya hitam, oren dan krim", False)]),
    "K12": dict(
        nama="Sans pekat sempit rata kiri + satu kata dalam kotak penuh (hitam atas putih)", ref="IMG_5797",
        versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F1", dakwat=2, ruang_tepi=8, tekstur="tiada", julat="5-8 perkataan",
        peta_warna=dict(utama=0, sokongan=1, penyambung=0, hiasan=1),
        warna=dict(latar=("putih", "#f7f5f8", "white"),
                   dakwat=[("hitam", "#0a0a0a", "black"), ("kuning", "#f7ee0a", "yellow")]),
        medium="Bold typographic quote poster, portrait.",
        latar="Solid white background.",
        susunan=("Five lines stacked in one tight block, every line aligned flush left on the same left edge, with "
                 "ragged right ends."),
        huruf={"utama": ("upper", "heavy condensed bold sans-serif capitals", "black"),
               "sokongan": ("upper", "heavy condensed bold black sans-serif capitals inside a solid yellow rectangular box", "black"),
               "penyambung": ("upper", "heavy condensed bold sans-serif capitals", "black")},
        hierarki="Every line has the same letter height.",
        hiasan="No icons, no illustrations.",
        margin="Narrow white margins on the left and right.",
        larangan="Flat solid fills, crisp edges. Only black, yellow and white. No outline, no shadow, no texture.",
        risiko=["baris boleh dipusatkan, bukan rata kiri", "noktah boleh hilang",
                "kotak boleh terlalu lebar atau terlalu sempit"],
        jangan_salin=["ayat Work in silence. Let your results speak."],
        qc=[("Semua huruf besar sans pekat sempit, tinggi huruf sama", True),
            ("Semua baris rata kiri pada tepi yang sama", True),
            ("Satu perkataan dalam kotak segi empat penuh, huruf gelap dalam kotak", True),
            ("Hujung kanan baris tidak sama (ragged)", False),
            ("Noktah ikut Spesifikasi Teks", False),
            ("Jarak baris rapat dan sekata", False),
            ("Tiada condong atau lengkung", False),
            ("Isi rata, tepi tajam", False)]),
    # 27 Nov 2026 (petang): K14-K18 (asalnya K9-K13; ditukar 28 Nov 2026 kerana sesi lain memakai K9-K13) dibuat Claude daripada lima gambar upload (arahan pengguna: jana semula gaya, ayat
    # baharu, hitam putih sahaja, semua model CPU). Belum diluluskan pengguna (1d); jana dibenarkan pengguna.
    "K14": dict(
        nama="Campuran caps inline + skrip berus + reben label + sinar (krim atas hijau gelap)", ref="IMG_5838",
        snc="belum didaftar", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F1", dakwat=3, ruang_tepi=9, tekstur="tiada (vektor rata)", julat="4-6 perkataan",
        warna=dict(latar=("hijau gelap", "#123a38", "black"),
                   dakwat=[("mint", "#8fc8c0", "white"), ("kuning cair", "#f2e4a0", "white"), ("krim", "#f4f1e2", "white")]),
        medium="Hand-lettered typographic quote poster, portrait.",
        latar="Solid black background.",
        susunan="Five lines stacked into one tall upright centered block; a fan of short rays sits above the top line.",
        huruf={"utama": ("upper", "tall bold condensed capitals with a thin black inline stripe inside each stroke", "white"),
               "sokongan": ("title", "large bold slanted brush script with a long swash tail", "white"),
               "penyambung": ("upper", "small bold black sans-serif capitals inside a small white ribbon banner with notched ends", "black")},
        hierarki="The last capital word is the tallest; the banner words are small.",
        hiasan="A fan of short white sunburst rays sits above the top line.",
        margin="Moderate black margins.",
        larangan="Flat clean vector fills. White on black only, no other colors, no shadow.",
        risiko=["garis inline boleh memecah huruf jadi dua", "reben boleh dibaca sebagai huruf tambahan",
                "skrip berus boleh salah eja", "baris pendek dalam reben boleh hilang"],
        jangan_salin=["ayat Choose People Who Choose You", "susunan baris tepat rujukan"],
        qc=[("Perkataan utama caps tinggi sempit dengan garis inline hitam", True),
            ("Perkataan sokongan skrip berus condong tebal", True),
            ("Perkataan penyambung huruf hitam dalam reben / label putih", True),
            ("Kipas sinar pendek di atas baris pertama", False),
            ("Perkataan utama terakhir paling tinggi", False),
            ("Blok tegak di tengah, tiada condong", False),
            ("Tepi rata bersih (vektor)", False),
            ("Satu dakwat putih atas hitam", False)]),
    "K15": dict(
        nama="Senarai sans pekat bertindan, setiap baris sama lebar (pelbagai warna atas hitam)", ref="IMG_5817",
        snc="belum didaftar", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F1", dakwat=4, ruang_tepi=9, tekstur="tiada (vektor rata)", julat="5-8 perkataan, satu idea setiap baris",
        warna=dict(latar=("hitam", "#151515", "black"),
                   dakwat=[("putih", "#f6f6f6", "white"), ("biru keluli", "#6a9ab4", "white"),
                           ("kelabu hangat", "#a89c94", "white"), ("merah karang", "#f04a55", "white")]),
        medium="Bold typographic list poster, portrait.",
        latar="Solid black background.",
        susunan="Every line is stretched to the same full width, forming one tight justified block of stacked lines.",
        huruf={"utama": ("upper", "heavy bold rounded-corner sans-serif capitals", "white"),
               "sokongan": ("upper", "heavy bold rounded-corner sans-serif capitals", "white"),
               "penyambung": ("upper", "heavy bold rounded-corner sans-serif capitals", "white")},
        hierarki="All lines share the same width, so shorter lines have taller letters.",
        hiasan="No icons, no ornaments.",
        margin="Moderate black margins.",
        larangan="Flat clean vector fills. White on black only, no other colors, no outline, no shadow.",
        risiko=["baris banyak: perkataan boleh berulang atau hilang", "perkataan berulang 'BE' boleh tertukar baris",
                "perkataan 7+ huruf boleh salah eja"],
        jangan_salin=["ayat Dream Inspire Focus Motivate", "kredit laman di bawah (SCHOOLPOSTERS.COM)"],
        qc=[("Semua huruf besar sans pekat tebal", True),
            ("Setiap baris sama lebar (blok rata kiri-kanan)", True),
            ("Satu idea setiap baris, susunan senarai", True),
            ("Baris pendek berhuruf lebih tinggi", False),
            ("Jarak baris rapat dan sekata", False),
            ("Tiada condong atau lengkung", False),
            ("Tiada hiasan", False),
            ("Satu dakwat putih atas hitam (warna oleh skrip)", False)]),
    "K16": dict(
        nama="Huruf tangan pelik tebal bertaut + bintik latar (oren-merah jambu atas merah wain)", ref="IMG_5819",
        snc="belum didaftar", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F2", dakwat=2, ruang_tepi=9, tekstur="kapur kering + percikan latar", julat="4-8 perkataan",
        warna=dict(latar=("merah wain", "#420a22", "black"),
                   dakwat=[("oren", "#f7a23a", "white"), ("merah jambu", "#f4527a", "white")]),
        medium="Hand-drawn quirky lettering quote poster, portrait.",
        latar="Solid black background with small scattered white specks.",
        susunan="All lines are packed into one tall tight block that fills the poster; letters interlock and lean playfully.",
        huruf={"utama": ("upper", "very large chunky quirky hand-drawn display capitals with uneven heights and angled strokes", "white"),
               "sokongan": ("upper", "large chunky quirky hand-drawn display capitals with uneven heights", "white"),
               "penyambung": ("upper", "small chunky quirky hand-drawn capitals tucked into a gap", "white")},
        hierarki="Main words are the largest; small words tuck into the gaps between them.",
        hiasan="No icons, no swashes.",
        margin="Moderate black margins.",
        larangan="A dry chalky texture inside the white letters. White on black only, no other colors, no shadow.",
        risiko=["huruf pelik boleh dibaca sebagai huruf lain", "huruf bertaut boleh menggabung perkataan",
                "bintik latar boleh jadi tanda baca rawak", "huruf berganda (ff, ee) boleh hilang"],
        jangan_salin=["ayat I Need Fantasy To Survive", "tandatangan / logo di bucu kanan bawah"],
        qc=[("Huruf tangan tebal pelik, tinggi tidak sekata", True),
            ("Blok padat, huruf bertaut, isi poster", True),
            ("Perkataan kecil terselit dalam ruang kosong", True),
            ("Tekstur kapur kering dalam huruf", False),
            ("Bintik kecil bertabur di latar", False),
            ("Garis dasar beralun, tiada condong blok", False),
            ("Tiada hiasan", False),
            ("Satu dakwat putih atas hitam", False)]),
    "K17": dict(
        nama="Huruf belon kartun tebal + kilat + titik percikan (kuning, garis biru gelap)", ref="IMG_5745",
        snc="belum didaftar", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F1", dakwat=3, ruang_tepi=7, tekstur="tiada (vektor rata)", julat="2-5 perkataan",
        warna=dict(latar=("putih pudar", "#fcfbf7", "black"),
                   dakwat=[("kuning", "#f4b744", "white"), ("biru gelap", "#163444", "white"), ("oren", "#e9874a", "white")]),
        medium="Cartoon bubble lettering quote poster, portrait.",
        latar="Solid black background.",
        susunan="All lines are stacked into one tight centered block; the letters touch and squeeze together like stickers.",
        huruf={"utama": ("upper", "very large puffy rounded cartoon bubble capitals with small black shine marks", "white"),
               "sokongan": ("upper", "large puffy rounded cartoon bubble capitals with small black shine marks", "white"),
               "penyambung": ("upper", "smaller puffy rounded cartoon bubble capitals", "white")},
        hierarki="Every line fills the block width; the letters bounce up and down a little.",
        hiasan="Small white dots and short splash strokes float around the block.",
        margin="Moderate black margins.",
        larangan="Flat clean vector fills. White on black only, no other colors, no shadow.",
        risiko=["tanda kilat boleh memecah huruf", "titik percikan boleh jadi tanda baca rawak",
                "huruf belon bersentuh boleh menggabung perkataan"],
        jangan_salin=["ayat Great Design Builds Trust", "huruf pudar di latar belakang"],
        qc=[("Huruf belon bulat tebal gaya kartun", True),
            ("Tanda kilat hitam kecil dalam huruf", True),
            ("Huruf rapat bersentuh, satu blok", True),
            ("Titik dan percikan kecil di sekeliling blok", False),
            ("Garis dasar melantun sedikit", False),
            ("Setiap baris hampir sama lebar", False),
            ("Tiada condong blok", False),
            ("Satu dakwat putih atas hitam", False)]),
    "K18": dict(
        nama="Huruf cop lusuh dalam bingkai terbuka + anak panah (hijau gelap atas biru air)", ref="IMG_5743",
        snc="belum didaftar", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=15, tekstur="cop getah lusuh + butir kertas", julat="2-4 perkataan",
        warna=dict(latar=("biru air", "#c4f2f2", "black"), dakwat=[("hijau gelap", "#06403f", "white")]),
        medium="Rubber stamp lettering quote poster, portrait.",
        latar="Solid black background.",
        susunan=("The words are stacked into one compact upright block inside a thick hand-drawn rectangular frame "
                 "with open gaps; a short arrow points to the small word."),
        huruf={"utama": ("upper", "very large bold hand-cut condensed block capitals", "white"),
               "sokongan": ("upper", "large bold hand-cut condensed block capitals", "white"),
               "penyambung": ("lower", "small bold hand-cut lowercase letters", "white")},
        hierarki="Main words are very large; the small word sits beside a short arrow.",
        hiasan="A thick hand-drawn rectangular frame with open gaps surrounds the block; a short white arrow points to the small word.",
        margin="Wide empty black margins.",
        larangan="A worn rubber-stamp texture with small speckled gaps in the white ink. White on black only, no other colors, no shadow.",
        risiko=["tekstur lusuh boleh memadam huruf", "bingkai boleh dibaca sebagai huruf I / L",
                "anak panah boleh hilang atau berganda", "tanda seru boleh hilang"],
        jangan_salin=["ayat Life is Rad!", "susunan baris tepat rujukan"],
        qc=[("Huruf blok tebal gaya cop, tepi kasar", True),
            ("Bingkai segi empat tebal terbuka mengelilingi blok", True),
            ("Tekstur lusuh (bintik kosong) dalam dakwat", True),
            ("Anak panah pendek menunjuk perkataan kecil", False),
            ("Perkataan kecil huruf kecil", False),
            ("Tanda seru ada", False),
            ("Blok tegak padat di tengah", False),
            ("Satu dakwat putih atas hitam", False)]),
    # K24 (28 Nov 2026): kad PERTAMA yang diisi daripada rekod decode (decode/IMG_5840.json, SK09 v1.2) + medan mata
    # Claude. Nombor K24 dipilih supaya tidak bertembung dengan K9-K23 di cawangan sesi lain. Kad diluluskan pengguna 28 Nov 2026.
    "K24": dict(
        nama="Skrip berus tebal licin, baris rapat, huruf condong (putih atas hitam)", ref="IMG_5840",
        versi=("v1.1 (28 Nov 2026; daripada rekod decode; DILULUSKAN pengguna 28 Nov 2026). v1.1 = pusingan 1: kata 'brush' "
               "dibuang dan tepi licin diminta, kerana QC B (SK10) menunjuk tepi kasar 26-57% lawan 4.1% pada upload"),
        kelas="F1", dakwat=1, ruang_tepi=11, tekstur="tiada", julat="2-4 perkataan",
        warna=dict(latar=("hitam", "#101010", "black"), dakwat=[("putih", "#fcfcfc", "white")]),
        medium="Hand-lettered script quote poster, portrait.",
        latar="Solid black background.",
        susunan=("Three lines stacked in one tight centered block; the lines sit close together and overlap "
                 "slightly, the baselines are almost level, and the letters lean to the right."),
        huruf={"utama": ("title", "very large heavy connected script lettering with thick solid strokes, smooth clean edges and a big capital", "white"),
               "sokongan": ("lower", "very large heavy connected script lettering with thick solid strokes and smooth clean edges", "white"),
               "penyambung": ("lower", "smaller heavy script lettering", "white")},
        hierarki="All the words are about the same size.",
        hiasan="The last letter of each line ends in a long flat horizontal swash.",
        margin="Wide empty black margins.",
        larangan="Flat solid white strokes with smooth clean vector edges. White on black only, no outline, no shadow.",
        risiko=["skrip bersambung: huruf boleh tertinggal atau bertambah", "ekor mendatar boleh dibaca sebagai huruf",
                "baris bertindih boleh menggabung perkataan"],
        jangan_salin=["ayat Know your worth", "susunan baris tepat rujukan"],
        decode=dict(rekod="decode/IMG_5840.json", versi="SK09 v1.2", jenis_susunan="lettering bertaut",
                    condong_blok=1.8, condong_huruf=23.5, indeks_tebal=0.24, kontras_strok=2.17, strok_nipis_pct=6.3,
                    kongsi_bentuk_terbesar=0.39, gelung_setiap_huruf=0.77, bentuk_blok="segi empat",
                    kepadatan_blok_pct=41.0, tepi_pct=dict(kiri=11.4, kanan=10.6, atas=13.6, bawah=12.7)),
        qc=[("Skrip berus tebal bersambung, strok licin", True),
            ("Huruf condong ke kanan, garis dasar hampir mendatar", True),
            ("Baris rapat dan sedikit bertindih, satu blok tengah", True),
            ("Semua perkataan hampir sama besar", False),
            ("Ekor mendatar panjang pada huruf akhir baris", False),
            ("Huruf awal besar pada perkataan pertama", False),
            ("Tepi strok tajam, isi rata", False),
            ("Putih satu warna atas hitam, tiada hiasan lain", False)]),
    # K25 (28 Nov 2026, keputusan pengguna): gaya berus kering daripada imej jana yang dipilih pengguna (K24t, ERNIE
    # seed 7, kad K24 v1.0). Frasa = kad K24 v1.0 yang menghasilkan imej itu, + garis bawah yang ERNIE tambah.
    # Ukuran daripada rekod decode imej itu (decode/K24t_ernie_s7.json). Belum dijana semula dengan kad ini.
    "K25": dict(
        nama="Skrip berus kering tebal + garis bawah berus (putih atas hitam)",
        ref="K24t ERNIE seed 7 (imej jana sendiri, lulus/K24t_ernie_s7.png); asal gaya IMG_5840",
        versi="v1.0 (28 Nov 2026; dibuat atas keputusan pengguna; belum diuji dengan jana baharu)",
        kelas="F1", dakwat=1, ruang_tepi=11, tekstur="tepi berus kering (dijana AI, bukan skrip)", julat="2-4 perkataan",
        warna=dict(latar=("hitam", "#000000", "black"), dakwat=[("putih", "#ffffff", "white")]),
        medium="Hand-lettered brush script quote poster, portrait.",
        latar="Solid black background.",
        susunan=("Three lines stacked in one tight centered block; the lines sit close together and overlap "
                 "slightly, the baselines are level, and the letters lean to the right."),
        huruf={"utama": ("title", "very large heavy connected brush script with thick strokes, dry-brush edges and a big capital", "white"),
               "sokongan": ("lower", "very large heavy connected brush script with thick strokes and dry-brush edges", "white"),
               "penyambung": ("lower", "smaller heavy brush script", "white")},
        hierarki="All the words are about the same size.",
        hiasan="One long dry brush stroke underlines the last line.",
        margin="Wide empty black margins.",
        larangan="Solid white strokes with rough dry-brush edges. White on black only, no outline, no shadow.",
        risiko=["skrip bersambung: huruf boleh tertinggal atau bertambah", "garis bawah boleh dibaca sebagai huruf",
                "tepi berus kering boleh jadi terlalu pecah pada model lain (FLUX 3 Klein: tepi kasar 35-109%)"],
        jangan_salin=["ayat Trust Your Pace (design K24t sudah memakainya)"],
        decode=dict(rekod="decode/K24t_ernie_s7.json", versi="SK09 v1.2", jenis_susunan="lettering bertaut",
                    condong_blok=0.0, condong_huruf=28.5, indeks_tebal=0.284, kontras_strok=2.46, strok_nipis_pct=14.9,
                    kongsi_bentuk_terbesar=0.39, gelung_setiap_huruf=0.85, tepi_kasar_pct=33.7, bentuk_blok="segi empat",
                    kepadatan_blok_pct=38.6, tepi_pct=dict(kiri=10.7, kanan=10.5, atas=16.1, bawah=16.2)),
        qc=[("Skrip berus tebal bersambung", True),
            ("Tepi strok berus kering (garis halus di hujung strok)", True),
            ("Huruf condong ke kanan, garis dasar mendatar", True),
            ("Satu garis bawah berus di bawah baris akhir", False),
            ("Baris rapat dan sedikit bertindih, satu blok tengah", False),
            ("Semua perkataan hampir sama besar", False),
            ("Huruf awal besar pada perkataan pertama", False),
            ("Putih satu warna, tiada hiasan lain selain garis bawah", False)]),
}


# v1.2 (26 Nov 2026): blok isi 3.2 (A-H) sebagai FRASA, hitam putih, untuk pembina ikut model (pembina.py).
# Diambil daripada kad di atas; tiada ciri baharu. Frasa disambung oleh aturan model, jadi tiada noktah di hujung.
# huruf[peranan]: penuh = sebutan pertama, ringkas = sebutan ulangan ("the same ..."); atau bekas + nama + dalam
# bagi perkataan yang duduk dalam bekas (label / kotak). sisi = hiasan di kiri dan kanan baris berbekas.
# hiasan_kotak = hiasan yang ada kotak sendiri (MOSS, FLUX 3 Klein): pada = atas / bawah blok.
# ukuran (piksel, kanvas 768x1024, lebar x tinggi): hanya K3 ada nilai contoh (khas.py, percubaan); kad lain pakai
# lalai pembina sehingga ukuran rujukan diukur daripada upload.
# rujukan = angka yang diukur skrip SK05 daripada gambar upload (sudut condong, ruang tepi); dipakai langkah 5b.
_SANS = dict(penuh="heavy condensed bold sans-serif capitals", ringkas="heavy condensed sans-serif capitals")
_K5 = dict(penuh="chunky bold hand-drawn capitals with a bouncy uneven baseline", ringkas="chunky hand-drawn capitals")
BLOK = {
    "K1": dict(
        medium="script typography poster", gaya="bold hand-lettered", latar_warna="solid black",
        latar_isi="a very subtle fine fabric grain", tepi="a soft dark shadow under the strokes",
        bentuk="one tight egg-shaped oval lockup", condong="slants to the right", sentuh="interlock",
        margin="wide empty black margins",
        huruf={"utama": dict(penuh="very large heavy connected brush script with big looping capitals",
                             ringkas="heavy connected brush script"),
               "sokongan": dict(penuh="large heavy connected brush script", ringkas="heavy connected brush script"),
               "penyambung": dict(penuh="small heavy brush script", ringkas="small heavy brush script")},
        tertinggi=None, hierarki="Small words sit in the gaps between the large words.",
        hiasan="Thick curling swash tails fill the empty spaces around the oval.", sisi=None, hiasan_kotak=[],
        tiada=["other colors", "outline"], ada="solid white strokes on a clean black background", sama_lebar=False),
    "K2": dict(
        medium="typographic quote poster", gaya="bold distressed", latar_warna="solid black", latar_isi=None,
        tepi="a gritty grunge texture",
        bentuk="one tight justified block in which every line is stretched to the same full width",
        condong=None, sentuh=None, margin="moderate black margins",
        huruf={"utama": dict(bekas="full-width solid white box", nama="box",
                             dalam="heavy condensed bold black sans-serif capitals"),
               "sokongan": _SANS, "penyambung": _SANS},
        tertinggi=None, hierarki="All lines share the same width, so shorter lines have taller letters.",
        hiasan="A thin white bar runs across the top, above the block.", sisi=None,
        hiasan_kotak=[dict(pada="atas", nama="bar", frasa="a thin solid white bar across the full width",
                           ayat="A thin white bar runs across the top, above the block")],
        tiada=["gray", "outline", "shadow"], ada="gritty textured fills on a clean black background",
        sama_lebar=True,
        # 27 Nov 2026 (Belajar SK, UKUR): SK05 pada IMG_5792 (736x736). Jalur atas terpotong di tepi gambar, jadi atas
        # tidak boleh diukur; atas / bawah = bawah sahaja (10.6). Sisi 13.5 / 13.3. Satu gambar: anggaran.
        rujukan=dict(condong_darjah=0.0, tepi_pct=10.6, tepi_sisi_pct=13.4, tepi_atas_bawah_pct=10.6,
                     sumber="SK05 pada IMG_5792 (atas terpotong)")),
    "K3": dict(
        medium="hand-lettering quote poster", gaya="flat vector", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean vector edges", bentuk="one tight block",
        condong="tilts slightly so each line rises toward the right", sentuh="touch and slightly overlap",
        margin="wide empty black margins",
        huruf={"utama": dict(penuh="huge heavy condensed bold sans-serif capitals",
                             ringkas="heavy condensed sans-serif capitals"),
               "sokongan": dict(penuh="large bold flowing brush script with a big looping initial capital",
                                ringkas="bold brush script"),
               "penyambung": dict(bekas="small solid white rectangular label", nama="label",
                                  dalam="small bold black sans-serif capitals")},
        tertinggi="akhir", hierarki=None, hiasan=None,
        sisi=dict(nama="sparkle", frasa="three short white sparkle strokes"), hiasan_kotak=[],
        tiada=["gray", "shadow", "texture"], ada="flat fills, sharp edges, and a clean empty background",
        sama_lebar=False,
        ukuran=dict(utama=(608, 168), tertinggi=(624, 216), sokongan=(512, 168), penyambung=(224, 80),
                    sisi=(72, 64)),
        # Diukur skrip SK05 daripada gambar upload IMG_5775 (salinan dashboard 236x354), 26 Nov 2026. Satu gambar.
        rujukan=dict(condong_darjah=7.6, tepi_pct=13.6, tepi_sisi_pct=13.6, tepi_atas_bawah_pct=15.5,
                     sumber="SK05 pada IMG_5775",
                     # Diukur SK08 --ukur pada IMG_5775 (236x354), 27 Nov 2026. Satu gambar, resolusi rendah:
                     # anggaran. IoU model dengan kelabu gambar = 0.389; kongsi kelabu dalam huruf 28.6% (model 35.3%).
                     bayang=dict(jenis="dalam", peranan=["sokongan"], arah_relatif_darjah=250, nisbah=0.4,
                                 warna_ukur="#b2b3b5", putih_ukur="#f1f1f3", iou=0.389, kongsi_ruj_pct=28.6,
                                 kongsi_model_pct=35.3, sumber="SK08 --ukur pada IMG_5775"))),
    "K4": dict(
        medium="typographic poster", gaya="vintage Victorian hand-lettered", latar_warna="solid black",
        latar_isi="tiny scattered white specks", tepi="a worn distressed print texture", bentuk="one tall column",
        condong=None, sentuh=None, margin="wide empty black margins",
        huruf={"utama": dict(penuh="very large decorative vintage serif capitals with an oversized first letter "
                                   "and slightly playful letter heights", ringkas="decorative vintage serif capitals"),
               "sokongan": dict(penuh="medium decorative vintage serif capitals",
                                ringkas="medium decorative vintage serif capitals"),
               "penyambung": dict(penuh="small serif capitals", ringkas="small serif capitals")},
        tertinggi=None, hierarki="Main lines are much larger than the small connecting words.",
        hiasan=("Thin ornamental rules made of dotted lines and small curled scrolls separate the lines, and "
                "symmetrical Victorian flourish ornaments sit above the top line and below the bottom line."),
        sisi=None,
        hiasan_kotak=[dict(pada="atas", nama="flourish", frasa="a symmetrical Victorian flourish ornament",
                           ayat="A symmetrical Victorian flourish ornament sits above the top line"),
                      dict(pada="bawah", nama="flourish", frasa="a symmetrical Victorian flourish ornament",
                           ayat="A matching flourish ornament sits below the bottom line")],
        hiasan_baki="Thin ornamental rules made of dotted lines and small curled scrolls separate the lines.",
        tiada=["other colors"], ada="one white ink on a clean black background", sama_lebar=False,
        # 27 Nov 2026 (Belajar SK, UKUR): SK05 pada kertas poster IMG_5764 (foto atas kayu, dipotong ke kertas 725x1169).
        # Atas 8.9, bawah 11.5 (purata 10.2); sisi kiri 10.9, kanan 16.7 (tepi kanan kertas terpotong foto): sisi = kiri.
        # Condong 1.1 (foto, bukan design): 0. Satu gambar: anggaran.
        rujukan=dict(condong_darjah=0.0, tepi_pct=10.2, tepi_sisi_pct=10.9, tepi_atas_bawah_pct=10.2,
                     sumber="SK05 pada kertas poster IMG_5764 (foto, anggaran)")),
    "K5": dict(
        medium="typographic quote poster", gaya="hand-drawn", latar_warna="solid black", latar_isi=None,
        tepi="a rough chalky distressed texture",
        bentuk="one tight rectangular block in which every line is stretched to the same width",
        condong=None, sentuh="touch and interlock", margin="wide empty black margins",
        huruf={"utama": _K5, "sokongan": _K5,
               "penyambung": dict(penuh="smaller bouncy hand-drawn lowercase letters",
                                  ringkas="bouncy hand-drawn lowercase letters")},
        tertinggi=None, hierarki="Main lines are the largest, and small lowercase words fill the gaps.",
        hiasan="Some letters end in long playful tails that hook under the next letters.", sisi=None,
        hiasan_kotak=[], tiada=["other colors"], ada="white chalky letters on a clean black background",
        sama_lebar=True),
    "K6": dict(
        medium="brush calligraphy poster", gaya="hand-lettered", latar_warna="solid black",
        latar_isi="a few tiny white star dots", tepi="a fine dry-brush grain in the strokes",
        bentuk="one tall block of equal-width lines", condong="rises slightly to the right", sentuh="interlock",
        margin="moderate black margins",
        huruf={"utama": dict(penuh="large flowing brush calligraphy script with thick downstrokes, thin upstrokes "
                                   "and looping capitals", ringkas="flowing brush calligraphy script"),
               "sokongan": dict(penuh="flowing connected brush script", ringkas="flowing connected brush script"),
               "penyambung": dict(penuh="small lowercase brush script", ringkas="small lowercase brush script")},
        tertinggi=None, hierarki="Large words span the full block width, and small words tuck in beside them.",
        hiasan=("Long ribbon-like swashes curl above the first line and below the last line, and swash tails fill "
                "the gaps."), sisi=None,
        hiasan_kotak=[dict(pada="atas", nama="swash", frasa="a long ribbon-like swash",
                           ayat="A long ribbon-like swash curls above the first line"),
                      dict(pada="bawah", nama="swash", frasa="a long ribbon-like swash",
                           ayat="A second ribbon-like swash curls below the last line")],
        hiasan_baki="Swash tails fill the gaps.",
        tiada=["other colors", "outline"], ada="solid white strokes on a clean black background", sama_lebar=True,
        # Diukur SK05 daripada IMG_5734 (640x768, salinan dashboard blob 947c5d62), 27 Nov 2026 (Belajar SK, UKUR).
        # Satu gambar; swash atas hampir mencecah tepi (atas 2.1%), jadi ruang atas / bawah sempit.
        rujukan=dict(condong_darjah=11.8, tepi_pct=4.3, tepi_sisi_pct=9.8, tepi_atas_bawah_pct=4.3,
                     sumber="SK05 pada IMG_5734")),
    "K7": dict(
        medium="script lettering quote poster", gaya="hand-lettered", latar_warna="solid black", latar_isi=None,
        tepi="a subtle fine print grain", bentuk="one tight block",
        condong="rises clearly toward the right", sentuh="nest closely", margin="moderate black margins",
        huruf={"utama": dict(penuh="very large bold flowing brush script with thick and thin strokes and big swash capitals",
                             ringkas="bold flowing brush script"),
               "sokongan": dict(penuh="large bold flowing brush script with a swash capital",
                                ringkas="bold flowing brush script"),
               "penyambung": dict(penuh="small bold sans-serif capitals with wide letter spacing",
                                  ringkas="small bold sans-serif capitals")},
        tertinggi=None, hierarki="Script words are large, and the small capital words sit in the gaps between them.",
        hiasan=("One long flourish swash sweeps under the last line, and curled swash tails extend from the first "
                "and last letters."), sisi=None,
        hiasan_kotak=[dict(pada="bawah", nama="swash", frasa="a long flourish swash",
                           ayat="One long flourish swash sweeps under the last line")],
        hiasan_baki="Curled swash tails extend from the first and last letters.",
        tiada=["other colors", "outline"], ada="solid white strokes on a clean black background", sama_lebar=False,
        # Diukur SK05 daripada 6 panel IMG_5765 (400x600 setiap satu), 26 Nov 2026: median; julat condong 10.1-14.5,
        # ruang tepi 5.4-10.3.
        rujukan=dict(condong_darjah=12.4, tepi_pct=6.2, tepi_sisi_pct=6.2, tepi_atas_bawah_pct=11.3,
                     sumber="SK05 pada IMG_5765, median 6 panel")),
    "K8": dict(
        medium="brush lettering quote poster", gaya="hand-drawn", latar_warna="solid black",
        latar_isi="a few small scattered white dots", tepi="slightly rough dry-marker edges", bentuk="one tight block",
        condong="tilts so each line rises toward the right", sentuh="sit close together", margin="wide empty black margins",
        huruf={"utama": dict(penuh="very large thick round brush-marker capitals with a bouncy uneven baseline",
                             ringkas="thick round brush-marker capitals"),
               "sokongan": dict(penuh="large thick round brush-marker capitals with a bouncy uneven baseline",
                                ringkas="thick round brush-marker capitals"),
               "penyambung": dict(penuh="smaller thick round brush-marker lowercase letters",
                                  ringkas="thick round brush-marker lowercase letters")},
        tertinggi=None, hierarki="One word is clearly the largest, and the small words tuck in tightly.",
        hiasan=None, sisi=None, hiasan_kotak=[], tiada=["other colors", "outline", "swashes"],
        ada="solid white strokes on a clean black background", sama_lebar=False,
        # Diukur SK05 daripada IMG_5735 (600x449, melintang; latar bertekstur), 26 Nov 2026. Satu gambar.
        rujukan=dict(condong_darjah=7.4, tepi_pct=12.2, sumber="SK05 pada IMG_5735",
                     # Diukur SK06 --ukur-tekstur pada IMG_5735 (600x449 JPEG, salinan dashboard blob 33a1f39f), 27 Nov
                     # 2026; penjana 'marker' ditala pada klein4b K8G s42 (18x24) supaya ukuran hasil = rujukan. Satu gambar.
                     tekstur=dict(jenis="marker", latar_halus=8.9, latar_sederhana=5.93, latar_kasar=5.22, dakwat_sd=8.21,
                                  dakwat_sd1=4.68, tepi_kasar=1.342, latar_median=27.0, lebar_blok=369,
                                  g_sederhana=5.72, g_kasar=4.75, g_dakwat=5.28, sumber="SK06 --ukur-tekstur pada IMG_5735",
                                  had_kekal=["butir bawah 1 px dan tepi marker kering tidak ditiru: pada JPEG 600x449 itu kesan "
                                             "mampatan. Pengguna 28 Nov 2026: tiada gambar asal lebih besar, jadi had ini "
                                             "kekal (bukan TINDAKAN ukur lagi)"]))),
    "K20": dict(
        medium="hand-lettered quote poster", gaya="playful", latar_warna="solid black",
        latar_isi="small white hearts scattered on the left and right sides", tepi="crisp clean vector edges",
        bentuk="one tight block", condong=None, sentuh="sit close together", margin="narrow black margins",
        huruf={"utama": dict(penuh="huge heavy rounded bold sans-serif capitals", ringkas="heavy rounded sans-serif capitals"),
               "sokongan": dict(penuh="large bold bouncy connected script with a looping capital",
                                ringkas="bold bouncy connected script"),
               "penyambung": dict(penuh="small bold bouncy connected script", ringkas="small bouncy script")},
        tertinggi=None, hierarki="The capital words are the widest lines, and the script lines are slightly narrower.",
        hiasan="One long swash tail sweeps under the last line.", sisi=None,
        hiasan_kotak=[dict(pada="bawah", nama="swash", frasa="a long swash tail",
                           ayat="One long swash tail sweeps under the last line")],
        tiada=["gray", "outline", "shadow", "texture"], ada="flat solid white fills on a clean black background",
        sama_lebar=False,
        rujukan=dict(condong_darjah=0.0, tepi_pct=3.8, tepi_sisi_pct=3.8, tepi_atas_bawah_pct=14.8,
                     sumber="SK05 pada IMG_5845 (1199x1799); condong 11.4 diukur tetapi dibaca 0 kerana ekor swash")),
    "K21": dict(
        medium="round badge typography design", gaya="clean hand-lettered", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean vector edges",
        bentuk="one round badge layout whose first line arcs over the top and whose last line arcs under the bottom",
        condong=None, sentuh=None, margin="wide black margins",
        huruf={"utama": dict(penuh="huge flowing brush script with tall loops", ringkas="flowing brush script"),
               "sokongan": dict(penuh="medium thin brush script", ringkas="thin brush script"),
               "penyambung": dict(penuh="bold condensed sans-serif capitals bent along the curve",
                                  ringkas="condensed sans-serif capitals bent along the curve")},
        tertinggi=None, hierarki="The center script word is by far the largest, and the curved lines are small.",
        hiasan=("Small four-pointed sparkle stars are spaced around the inside of the circle, and two small hearts sit "
                "under the large word."), sisi=None, hiasan_kotak=[],
        tiada=["gray", "outline", "circle line", "shadow"], ada="flat solid white fills on a clean black background",
        sama_lebar=False,
        rujukan=dict(condong_darjah=0.0, tepi_pct=7.0, sumber="SK05 pada IMG_5846 (1200x1200); lencana bulat, condong dibaca 0")),
    "K22": dict(
        medium="script lettering quote poster", gaya="hand-lettered", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean edges", bentuk="one tight block with one word on each line",
        condong="rises slightly toward the right", sentuh="interlock", margin="moderate black margins",
        huruf={"utama": dict(penuh="very large bold connected brush script with thick and thin strokes and a big looping capital",
                             ringkas="bold connected brush script"),
               "sokongan": dict(penuh="large bold connected brush script with thick and thin strokes",
                                ringkas="bold connected brush script"),
               "penyambung": dict(penuh="medium bold connected brush script", ringkas="bold connected brush script")},
        tertinggi=None, hierarki="All words are similar in size, and the first and last words are the widest.",
        hiasan="Long curled swash tails extend from the first letter and the last letter, and one swash underlines the last word.",
        sisi=None,
        hiasan_kotak=[dict(pada="bawah", nama="swash", frasa="a long curled swash",
                           ayat="One long curled swash underlines the last word")],
        hiasan_baki="Long curled swash tails extend from the first letter and the last letter.",
        tiada=["gray", "outline", "shadow", "texture"], ada="solid white strokes on a clean black background",
        sama_lebar=False,
        rujukan=dict(condong_darjah=1.9, tepi_pct=11.0, tepi_sisi_pct=11.0, tepi_atas_bawah_pct=13.2,
                     sumber="SK05 pada IMG_5840 (736x981)")),
    "K23": dict(
        medium="typographic quote poster", gaya="bold distressed", latar_warna="solid black", latar_isi=None,
        tepi="a heavy scratched and speckled distressed texture",
        bentuk="one tight justified block in which every line is stretched to the same full width",
        condong=None, sentuh="almost touch", margin="wide black margins",
        huruf={"utama": dict(penuh="gigantic ultra condensed heavy sans-serif capitals filling about half the block height",
                             ringkas="ultra condensed heavy sans-serif capitals"),
               "sokongan": _SANS, "penyambung": _SANS},
        tertinggi=None, hierarki="All lines share the same width, and the main word is far taller than every other line.",
        hiasan=None, sisi=None, hiasan_kotak=[],
        tiada=["gray", "outline", "shadow"], ada="gritty scratched white letters on a clean black background",
        sama_lebar=True,
        # 27 Nov 2026 (Belajar SK, UKUR): diukur semula di DALAM panel koral IMG_5793 (crop 801x1122, dakwat gelap ->
        # putih atas hitam). Ukuran pertama (15.4 / 16.6) silap: ia ruang panel dalam bingkai hitam, bukan ruang teks.
        rujukan=dict(condong_darjah=0.0, tepi_pct=6.1, tepi_sisi_pct=8.5, tepi_atas_bawah_pct=6.1,
                     sumber="SK05 pada panel koral IMG_5793 (801x1122)",
                     # SK06 v1.4 ukur_calar pada panel yang sama (blok 664 px). Penjana ditala pada moss K12F s42:
                     # hasil 1.85 / 18.8 / 21.0 (beza <= 25%). Satu gambar, ada tera air samar: bukti lemah.
                     tekstur=dict(jenis="calar", lubang_pct=2.08, calar_pct=24.9, calar_panjang=21.5, lebar_blok=664,
                                  g_bil_calar=800, g_ambang_bintik=3.4, g_panjang=20,
                                  sumber="SK06 ukur_calar pada panel koral IMG_5793"))),
    "K9": dict(
        medium="brush script quote poster", gaya="hand-lettered", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean edges", bentuk="one tight block", condong="rises clearly toward the right",
        sentuh="nest closely and overlap slightly", margin="wide empty black margins",
        huruf={"utama": dict(penuh="very large heavy connected brush script with thick strokes and a big looping capital",
                             ringkas="heavy connected brush script"),
               "sokongan": dict(penuh="large heavy connected brush script", ringkas="heavy connected brush script"),
               "penyambung": dict(penuh="smaller heavy brush script", ringkas="heavy brush script")},
        tertinggi=None, hierarki="The two main words are large, and the small word sits between them.",
        hiasan="One long tapered brush swash underlines the last line.", sisi=None,
        hiasan_kotak=[dict(pada="bawah", nama="swash", frasa="a long tapered brush swash underline",
                           ayat="One long tapered brush swash underlines the last line")],
        tiada=["other colors", "outline", "shadow"], ada="solid white strokes on a clean black background",
        sama_lebar=False,
        # Diukur SK05 daripada IMG_5810 (736x1308, 9:16), 27 Nov 2026. Satu gambar. Bayang lembut termasuk dalam kotak
        # blok (anggaran). Ruang tepi ditukar ke 3:4 (blok dikekalkan nisbah): asal sisi 9.4 / atas-bawah 17.2.
        rujukan=dict(condong_darjah=15.5, tepi_pct=17.2, tepi_sisi_pct=19.6, tepi_atas_bawah_pct=17.2,
                     sumber="SK05 pada IMG_5810")),
    "K10": dict(
        medium="typographic quote poster", gaya="bold distressed", latar_warna="solid black", latar_isi=None,
        tepi="a gritty grunge texture",
        bentuk="one tall narrow justified block in which every line is stretched to exactly the same width",
        condong=None, sentuh=None, margin="wide empty black margins on the left and right",
        huruf={"utama": dict(penuh="huge heavy condensed bold sans-serif capitals", ringkas="heavy condensed sans-serif capitals"),
               "sokongan": _SANS, "penyambung": _SANS},
        tertinggi=None, hierarki="All lines share the same width, so the short words are much taller than the long words.",
        hiasan=None, sisi=None, hiasan_kotak=[], tiada=["gray", "outline", "shadow"],
        ada="solid white letters on a clean black background", sama_lebar=True,
        # Diukur 27 Nov 2026 daripada IMG_5804 (736x1308): SK05 + unjuran baris (baris tidak condong, boleh diasingkan).
        # Baris (px asal): BE 393, MORE 164, DO 369, MORE 164; lebar blok 432. Skala 0.783 ke 3:4.
        ukuran=dict(utama=(336, 296), sokongan=(336, 128), penyambung=(336, 128), sisi=(72, 64)),
        rujukan=dict(condong_darjah=0.0, tepi_pct=7.0, tepi_sisi_pct=28.0, tepi_atas_bawah_pct=7.0,
                     sumber="SK05 pada IMG_5804 (asal sisi 20.6 / atas-bawah 7.0)")),
    "K11": dict(
        medium="typographic quote poster", gaya="bold flat", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean edges", bentuk="one tight block of four huge lines that fills almost the full width",
        condong=None, sentuh=None, margin="narrow black margins",
        huruf={"utama": dict(penuh="huge heavy bold sans-serif capitals", ringkas="heavy bold sans-serif capitals"),
               "sokongan": dict(bekas="solid white box with rough brush-painted edges", nama="box",
                                dalam="huge heavy bold black sans-serif capitals"),
               "penyambung": dict(penuh="small bold sans-serif letters in sentence case",
                                  ringkas="small bold sans-serif letters")},
        tertinggi=None, hierarki="The four big lines are all the same height, and the bottom line is very small.",
        hiasan="A short white brush dash sits on each side of the small bottom line.", sisi=None, hiasan_kotak=[],
        tiada=["gray", "outline", "shadow", "texture"], ada="flat fills, sharp edges, and a clean empty background",
        sama_lebar=False,
        # Diukur 27 Nov 2026 daripada IMG_5796 (1024x1536): SK05 + unjuran baris. Baris (px asal): 319, kotak 350, 315,
        # 317, baris kecil 37; lebar 898-972. Skala 0.663 ke 3:4. Baris kecil 25 px dinaikkan ke 40 px (had boleh dibaca
        # AI pada 768x1024; bukan ukuran rujukan).
        ukuran=dict(utama=(616, 208), sokongan=(648, 232), penyambung=(352, 40), sisi=(72, 64)),
        rujukan=dict(condong_darjah=0.0, tepi_pct=4.6, tepi_sisi_pct=7.7, tepi_atas_bawah_pct=4.6,
                     sumber="SK05 pada IMG_5796 (asal sisi 2.2 / atas-bawah 4.6)")),
    "K12": dict(
        medium="typographic quote poster", gaya="bold flat", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean edges",
        bentuk="one tight block in which every line is aligned flush left on the same left edge, with ragged right ends",
        condong=None, sentuh=None, margin="narrow black margins",
        huruf={"utama": _SANS, "penyambung": _SANS,
               "sokongan": dict(bekas="solid white rectangular box", nama="box",
                                dalam="heavy condensed bold black sans-serif capitals")},
        tertinggi=None, hierarki="Every line has the same letter height.", hiasan=None, sisi=None, hiasan_kotak=[],
        tiada=["gray", "outline", "shadow", "texture"], ada="flat fills, sharp edges, and a clean empty background",
        sama_lebar=False,
        # Diukur 27 Nov 2026 daripada IMG_5797 (1024x1536): SK05 + unjuran baris. Baris (px asal): 241, 223, 212, kotak
        # 267, 232; baris terpanjang 951. Skala 0.665 ke 3:4. Kotak pembina dipusatkan; rata kiri ditulis dalam frasa.
        ukuran=dict(utama=(640, 152), sokongan=(640, 176), penyambung=(640, 144), sisi=(72, 64)),
        rujukan=dict(condong_darjah=0.0, tepi_pct=8.3, tepi_sisi_pct=8.3, tepi_atas_bawah_pct=10.2,
                     sumber="SK05 pada IMG_5797 (asal sisi 3.0 / atas-bawah 10.2)")),
    # K14-K18 (asalnya K9-K13; ditukar 28 Nov 2026 kerana sesi lain memakai K9-K13) (27 Nov 2026 petang). rujukan: SK05 pada gambar upload (rujukan/), satu gambar setiap kad. Sudut condong
    # TIDAK dipakai (condong=None): kad tegak, dan SK05 tidak dapat mengasingkan baris pada gambar ini (baris=[100]),
    # jadi sudut yang diukur (K16 5.0, K17 -2.7, K18 4.8) tidak boleh dipercayai; disimpan sebagai rekod sahaja.
    "K14": dict(
        medium="hand-lettering quote poster", gaya="flat vector", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean vector edges", bentuk="one tall upright centered block", condong=None,
        sentuh="sit close together", margin="moderate black margins",
        huruf={"utama": dict(penuh="tall bold condensed capitals with a thin black inline stripe inside each stroke",
                             ringkas="tall condensed inline capitals"),
               "sokongan": dict(penuh="large bold slanted brush script with a long swash tail",
                                ringkas="bold slanted brush script"),
               "penyambung": dict(bekas="small white ribbon banner with notched ends", nama="banner",
                                  dalam="small bold black sans-serif capitals")},
        tertinggi="akhir", hierarki=None, hiasan="A fan of short white sunburst rays sits above the top line.",
        sisi=None,
        hiasan_kotak=[dict(pada="atas", nama="rays", frasa="a fan of short white sunburst rays",
                           ayat="A fan of short white sunburst rays sits above the top line")],
        tiada=["gray", "shadow", "texture"], ada="flat fills, sharp edges, and a clean empty background",
        sama_lebar=False,
        rujukan=dict(condong_darjah=None, tepi_pct=9.3, tepi_sisi_pct=15.7, tepi_atas_bawah_pct=9.2,
                     sumber="SK05 pada IMG_5838 (600x793)")),
    "K15": dict(
        medium="typographic list poster", gaya="bold flat", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean vector edges",
        bentuk="one tight justified block in which every line is stretched to the same full width",
        condong=None, sentuh=None, margin="moderate black margins",
        huruf={"utama": dict(penuh="heavy bold rounded-corner sans-serif capitals", ringkas="heavy sans-serif capitals"),
               "sokongan": dict(penuh="heavy bold rounded-corner sans-serif capitals", ringkas="heavy sans-serif capitals"),
               "penyambung": dict(penuh="heavy bold rounded-corner sans-serif capitals", ringkas="heavy sans-serif capitals")},
        tertinggi=None, hierarki="All lines share the same width, so shorter lines have taller letters.",
        hiasan=None, sisi=None, hiasan_kotak=[],
        tiada=["gray", "outline", "shadow", "ornaments"], ada="flat fills, sharp edges, and a clean empty background",
        sama_lebar=True,
        rujukan=dict(condong_darjah=None, tepi_pct=8.8, tepi_sisi_pct=8.8, tepi_atas_bawah_pct=8.4,
                     sumber="SK05 pada IMG_5817 (736x1137); bawah 13.5 termasuk kredit laman, tidak dipakai")),
    "K16": dict(
        medium="quirky lettering quote poster", gaya="hand-drawn", latar_warna="solid black",
        latar_isi="small scattered white specks", tepi="a dry chalky texture",
        bentuk="one tall tight block that fills the poster", condong=None, sentuh="interlock",
        margin="moderate black margins",
        huruf={"utama": dict(penuh="very large chunky quirky hand-drawn display capitals with uneven heights and angled strokes",
                             ringkas="chunky quirky hand-drawn capitals"),
               "sokongan": dict(penuh="large chunky quirky hand-drawn display capitals with uneven heights",
                                ringkas="chunky quirky hand-drawn capitals"),
               "penyambung": dict(penuh="small chunky quirky hand-drawn capitals tucked into a gap",
                                  ringkas="small quirky hand-drawn capitals")},
        tertinggi=None, hierarki="Main words are the largest, and small words tuck into the gaps between them.",
        hiasan=None, sisi=None, hiasan_kotak=[],
        tiada=["other colors", "shadow", "swashes"], ada="white chalky letters on a clean black background",
        sama_lebar=False,
        rujukan=dict(condong_darjah=None, tepi_pct=8.5, tepi_sisi_pct=10.9, tepi_atas_bawah_pct=7.8,
                     condong_ukur=5.0, sumber="SK05 pada IMG_5819 (1200x1500, latar bertekstur)")),
    "K17": dict(
        medium="cartoon lettering quote poster", gaya="flat vector cartoon", latar_warna="solid black",
        latar_isi=None, tepi="crisp clean vector edges", bentuk="one tight centered block", condong=None,
        sentuh="touch and squeeze together", margin="moderate black margins",
        huruf={"utama": dict(penuh="very large puffy rounded cartoon bubble capitals with small black shine marks",
                             ringkas="puffy bubble capitals"),
               "sokongan": dict(penuh="large puffy rounded cartoon bubble capitals with small black shine marks",
                                ringkas="puffy bubble capitals"),
               "penyambung": dict(penuh="smaller puffy rounded cartoon bubble capitals", ringkas="smaller bubble capitals")},
        tertinggi=None, hierarki="Every line fills the block width, and the letters bounce up and down a little.",
        hiasan="Small white dots and short splash strokes float around the block.", sisi=None,
        hiasan_kotak=[], hiasan_baki="Small white dots and short splash strokes float around the block.",
        tiada=["gray", "shadow", "outline"], ada="flat fills and a clean black background",
        sama_lebar=True,
        rujukan=dict(condong_darjah=None, tepi_pct=7.5, tepi_sisi_pct=8.1, tepi_atas_bawah_pct=6.0,
                     condong_ukur=-2.7, sumber="SK05 pada IMG_5745 (581x765, latar cerah)")),
    "K18": dict(
        medium="rubber stamp lettering quote poster", gaya="hand-printed", latar_warna="solid black", latar_isi=None,
        tepi="a worn rubber-stamp texture with small speckled gaps", bentuk="one compact upright block",
        condong=None, sentuh="sit close together", margin="wide empty black margins",
        huruf={"utama": dict(penuh="very large bold hand-cut condensed block capitals",
                             ringkas="bold hand-cut block capitals"),
               "sokongan": dict(penuh="large bold hand-cut condensed block capitals",
                                ringkas="bold hand-cut block capitals"),
               "penyambung": dict(penuh="small bold hand-cut lowercase letters beside a short white arrow",
                                  ringkas="small hand-cut lowercase letters")},
        tertinggi=None, hierarki="Main words are very large, and the small word sits beside a short arrow.",
        hiasan="A thick hand-drawn rectangular frame with open gaps surrounds the whole block.", sisi=None,
        hiasan_kotak=[dict(pada="atas", nama="frame", frasa="the top bar of a thick hand-drawn open frame",
                           ayat="A thick hand-drawn rectangular frame with open gaps surrounds the whole block"),
                      dict(pada="bawah", nama="frame", frasa="the bottom bar of the same open frame",
                           ayat="The bottom bar of the frame runs under the last line")],
        hiasan_baki="A short white arrow points to the small word.",
        tiada=["other colors", "shadow"], ada="worn white stamped ink on a clean black background",
        sama_lebar=False,
        rujukan=dict(condong_darjah=None, tepi_pct=15.3, tepi_sisi_pct=23.1, tepi_atas_bawah_pct=14.8,
                     condong_ukur=4.8, sumber="SK05 pada IMG_5743 (800x800 segi empat; disesuaikan ke 3:4)")),
    "K24": dict(
        medium="script lettering quote poster", gaya="hand-lettered", latar_warna="solid black", latar_isi=None,
        tepi="smooth clean vector edges", bentuk="one tight block", condong=None,
        sentuh="sit close together and overlap slightly", margin="wide empty black margins",
        huruf={"utama": dict(penuh="very large heavy connected script lettering with thick solid strokes and smooth clean edges, leaning to the right, with a big capital",
                             ringkas="heavy connected script lettering with smooth clean edges"),
               "sokongan": dict(penuh="very large heavy connected script lettering with thick solid strokes and smooth clean edges, leaning to the right",
                                ringkas="heavy connected script lettering with smooth clean edges"),
               "penyambung": dict(penuh="smaller heavy script lettering", ringkas="heavy script lettering")},
        tertinggi=None, hierarki="All the words are about the same size.",
        hiasan="The last letter of each line ends in a long flat horizontal swash.", sisi=None, hiasan_kotak=[],
        tiada=["other colors", "outline", "shadow"], ada="solid white strokes on a clean black background",
        sama_lebar=False,
        # Untuk ayat 3 baris (julat kad 2-4 perkataan); ayat 5 baris gagal semakan 3.11 (di luar julat kad).
        # Kotak baris (piksel, kanvas 768x1024) daripada kotak kata rekod decode: lebar kata 78% / 60% lebar gambar,
        # tinggi blok 74% kanvas dibahagi tiga baris (baris bertindih dalam rujukan; kotak tidak bertindih).
        ukuran=dict(utama=(592, 248), sokongan=(464, 248), penyambung=(296, 120)),
        # Diukur SK09 v1.2 daripada IMG_5840 (736x981, 3:4), 28 Nov 2026. Satu gambar. Blok hampir mendatar (1.8 darjah):
        # SK01 v1.1 meluruskan imej jana ke sudut ini (keputusan pengguna 28 Nov 2026). Condong HURUF (23.5 darjah)
        # ialah urusan prompt, bukan SK01.
        rujukan=dict(condong_darjah=1.8, tepi_pct=10.6, tepi_sisi_pct=10.6, tepi_atas_bawah_pct=12.7,
                     sumber="SK09 v1.2 pada IMG_5840 (decode/IMG_5840.json)")),
    "K25": dict(
        medium="brush script quote poster", gaya="hand-lettered", latar_warna="solid black", latar_isi=None,
        tepi="rough dry-brush edges", bentuk="one tight block", condong=None,
        sentuh="sit close together and overlap slightly", margin="wide empty black margins",
        huruf={"utama": dict(penuh="very large heavy connected brush script with thick strokes and dry-brush edges, leaning to the right, with a big capital",
                             ringkas="heavy connected brush script"),
               "sokongan": dict(penuh="very large heavy connected brush script with thick strokes and dry-brush edges, leaning to the right",
                                ringkas="heavy connected brush script"),
               "penyambung": dict(penuh="smaller heavy brush script", ringkas="heavy brush script")},
        tertinggi=None, hierarki="All the words are about the same size.",
        hiasan="One long dry brush stroke underlines the last line.", sisi=None,
        hiasan_kotak=[dict(pada="bawah", nama="swash", frasa="a long dry brush stroke underline",
                           ayat="One long dry brush stroke underlines the last line")],
        tiada=["other colors", "outline", "shadow"], ada="solid white strokes on a clean black background",
        sama_lebar=False,
        # Kotak baris untuk ayat 3 baris (julat kad 2-4 perkataan); ayat 5 baris gagal semakan 3.11 (di luar julat).
        ukuran=dict(utama=(592, 232), sokongan=(464, 232), penyambung=(296, 112)),
        # Diukur SK09 v1.2 daripada imej jana yang dipilih pengguna (selepas diluruskan), 28 Nov 2026. Satu imej.
        rujukan=dict(condong_darjah=0.0, tepi_pct=10.5, tepi_sisi_pct=10.5, tepi_atas_bawah_pct=16.1,
                     sumber="SK09 v1.2 pada lulus/K24t_ernie_s7.png (decode/K24t_ernie_s7.json)")),
}


# ---------------------------------------------------------------------------------------------------------------
# 27 Nov 2026 (petang): lima gambar upload baharu, larian v1.2 kedua (arahan pengguna: ayat dipilih Claude, CPU,
# hitam putih, 3 seed). K30-K33 (asalnya K9-K12, kemudian K14-K17; dinamakan semula 28 Nov 2026 kerana cawangan lain memakai nombor itu) = kad baharu dibuat Claude daripada gambar (diluluskan pengguna
# 28 Nov 2026). IMG_5727 = poster yang sama dengan K4 (IMG_5764), jadi kad K4 dipakai (langkah 1b).
# Gambar rujukan disimpan di designs/lettering-v1/rujukan/ (langkah 1a). Ruang tepi + condong diukur SK05 v1.1;
# warna dakwat diukur (k-means piksel dakwat, anggaran). Ayat cadangan Claude; saringan trademark: lihat
# designs/lettering-v1/qc/v12c_ayat.json.
AYAT.update({
    # 'Bold Moves' ditolak saringan trademark (permohonan BOLD MOVES 98713641, pakaian, masih hidup) -> 'Rise Anyway'. Huruf ayat R, T, O (asalnya B, N, Y) supaya tidak sama dengan cawangan lain.
    "R": dict(nama="pendek", laluan=1, ayat="Rise Anyway",
              baris=[("Rise", "utama"), ("Anyway", "utama")]),
    "T": dict(nama="sederhana", laluan=2, ayat="Little Wins Build Brave Days",
              baris=[("Little", "sokongan"), ("Wins", "utama"), ("Build", "penyambung"), ("Brave", "sokongan"),
                     ("Days", "utama")]),
    "S": dict(nama="sederhana", laluan=2, ayat="Still Waiting For My Brilliant Idea",
              baris=[("Still", "penyambung"), ("Waiting", "utama"), ("For My", "penyambung"), ("Brilliant", "sokongan"),
                     ("Idea", "utama")]),
    "F": dict(nama="sederhana", laluan=2, ayat="Hard Days Forge Steady Hearts",
              baris=[("Hard Days", "sokongan"), ("Forge", "utama"), ("Steady", "sokongan"), ("Hearts", "utama")]),
    "O": dict(nama="pendek", laluan=1, ayat="Joy Is Loud!",
              baris=[("Joy", "utama"), ("Is", "penyambung"), ("Loud!", "utama")]),
})

KAD.update({
    "K30": dict(
        nama="Skrip sukan tebal bertaut + ekor swash bawah (krim atas hitam)", ref="IMG_5852",
        snc="belum", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F1", dakwat=1, ruang_tepi=11, tekstur="tiada (vektor rata)", julat="1-3 perkataan",
        warna=dict(latar=("hitam", "#1a1a1a", "black"), dakwat=[("krim", "#fef2db", "white")]),
        medium="Hand-lettered sports script typography poster, portrait.",
        latar="Solid black background.",
        susunan=("The words are stacked into one compact two-line lockup; the second line is shifted to the right "
                 "and the whole lockup rises toward the right."),
        huruf={"utama": ("title", "very large heavy connected sports script with thick even strokes, sharp angled "
                                  "cuts and a tall swash capital", "white"),
               "sokongan": ("title", "large heavy connected sports script", "white"),
               "penyambung": ("lower", "small heavy connected sports script", "white")},
        hierarki="Both words are the same large size.",
        hiasan="A long tapered swash tail sweeps from the end of the last word back under the bottom line.",
        margin="Moderate black margins.",
        larangan="Clean flat white strokes, no texture, no outline. White on black only, no other colors.",
        risiko=["ekor swash boleh dibaca sebagai huruf tambahan", "skrip bersambung: salah ejaan lebih tinggi",
                "huruf awal swash yang tinggi boleh menelan huruf kedua"],
        jangan_salin=["ayat Damn Good", "susunan baris tepat rujukan"],
        qc=[("Skrip sukan tebal bersambung, strok tebal sekata, potongan bersudut", True),
            ("Satu ekor swash panjang di bawah baris akhir", True),
            ("Dua baris rapat, baris kedua dianjak ke kanan", True),
            ("Huruf awal tinggi dengan swash", False),
            ("Blok naik ke kanan", False),
            ("Tepi licin, vektor rata, tiada tekstur", False),
            ("Satu warna cerah atas hitam", False),
            ("Tiada hiasan lain", False)]),
    "K31": dict(
        nama="Berus kering huruf besar + skrip dalam kapsul + doodle (krim + oren atas hitam)", ref="IMG_5751",
        snc="belum", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F2", dakwat=2, ruang_tepi=9, tekstur="lusuh berus kering", julat="4-6 perkataan",
        warna=dict(latar=("hitam", "#191919", "black"), dakwat=[("krim", "#e7d6c1", "white"), ("oren", "#fb683f", "white")]),
        peta_warna=dict(utama=1, sokongan=0, penyambung=0, hiasan=0),   # perkataan utama oren, lain krim
        medium="Hand-lettered motivational typography poster, portrait.",
        latar="Solid black background.",
        susunan="All lines are stacked into one tight centered block; the large lines tilt slightly upward to the right.",
        huruf={"utama": ("upper", "very large bold rough dry-brush capitals with a slight forward slant", "white"),
               "sokongan": ("upper", "large bold rough dry-brush capitals", "white"),
               "penyambung": ("lower", "small lowercase brush script inside a thin outlined oval capsule", "white")},
        hierarki="Main words are the largest, and the small script word sits in its capsule between the big lines.",
        hiasan=("Small hand-drawn doodles surround the block: a tiny crown above the top line, a few outline stars, "
                "a small heart, a smiley face, curved arrows and short sparkle dashes."),
        margin="Moderate black margins.",
        larangan="Rough dry-brush texture inside the white letters. White on black only, no other colors.",
        risiko=["doodle boleh jadi huruf atau tanda rawak", "kapsul boleh hilang atau menelan perkataan",
                "tekstur berus kering boleh memutus huruf"],
        jangan_salin=["ayat Small Steps make Big Dreams", "perkataan POSSIBLE di bawah", "susunan baris tepat rujukan"],
        qc=[("Huruf besar berus kering tebal, tepi kasar", True),
            ("Perkataan penyambung skrip kecil dalam kapsul bujur bergaris", True),
            ("Doodle kecil (mahkota, bintang, hati, senyum, anak panah) di sekeliling blok", True),
            ("Blok rapat di tengah", False),
            ("Baris besar condong sedikit naik ke kanan", False),
            ("Tekstur lusuh dalam huruf", False),
            ("Perkataan utama paling besar", False),
            ("Tiada teks lain", False)]),
    "K32": dict(
        nama="Huruf tangan ganjil bercampur + terminal ikal + lusuh saring (dua biru atas biru gelap)", ref="IMG_5739",
        snc="belum", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F2", dakwat=2, ruang_tepi=9, tekstur="lusuh cetakan saring", julat="5-8 perkataan",
        warna=dict(latar=("biru gelap", "#011841", "black"),
                   dakwat=[("biru pucat", "#b9e6f8", "white"), ("biru cerah", "#81d2f5", "white")]),
        peta_warna=dict(utama=0, sokongan=1, penyambung=0, hiasan=1),
        medium="Quirky hand-drawn typography poster, portrait.",
        latar="Solid black background.",
        susunan=("All lines are packed into one tall tight centered block; each line is stretched to the block "
                 "width and the words interlock like a puzzle."),
        huruf={"utama": ("upper", "very large quirky hand-drawn display capitals mixing tall condensed letters, "
                                  "curly hooked terminals and round ball ends", "white"),
               "sokongan": ("upper", "large quirky hand-drawn display capitals with curly terminals", "white"),
               "penyambung": ("upper", "small hand-drawn capitals tucked tightly beside the big words", "white")},
        hierarki="Each line has its own letter style and size, and the main words are the biggest.",
        hiasan="A few letters have playful curly swirls, and one long curved stroke underlines a main word.",
        margin="Moderate black margins.",
        larangan="Worn screen-print speckle texture in the white letters. White on black only, no other colors.",
        risiko=["huruf ganjil boleh dibaca huruf lain", "perkataan kecil boleh terbalik atau berulang",
                "perkataan panjang (WAITING, BRILLIANT) berisiko salah eja"],
        jangan_salin=["ayat I can't think of anything to draw", "susunan baris tepat rujukan"],
        qc=[("Gaya huruf berbeza setiap baris, ganjil dan main-main", True),
            ("Blok tinggi rapat, baris diregang selebar blok, bertaut", True),
            ("Terminal ikal / bola pada sebahagian huruf", True),
            ("Perkataan kecil terselit di sisi perkataan besar", False),
            ("Tekstur bintik cetakan saring", False),
            ("Satu garis lengkung di bawah perkataan utama", False),
            ("Perkataan utama paling besar", False),
            ("Tiada teks lain", False)]),
    "K33": dict(
        nama="Blok huruf tangan cop kering + kurungan tebal + anak panah (hijau tua atas biru air)", ref="IMG_5743",
        snc="belum", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=15, tekstur="lusuh cop kering", julat="2-4 perkataan",
        warna=dict(latar=("biru air pucat", "#ccfcfe", "black"), dakwat=[("hijau tua", "#043e3f", "white")]),
        medium="Hand-drawn stamped typography poster, portrait.",
        latar="Solid black background.",
        susunan="The words are stacked into one compact upright block wrapped by thick hand-drawn bracket strokes.",
        huruf={"utama": ("upper", "very large chunky hand-drawn block capitals with slightly uneven edges", "white"),
               "sokongan": ("upper", "large chunky hand-drawn block capitals", "white"),
               "penyambung": ("upper", "small chunky hand-drawn capitals", "white")},
        hierarki="The two main words are huge, and the small word tucks in beside a short arrow between them.",
        hiasan=("A short hand-drawn arrow points to the small word, and thick rough bracket strokes run along the "
                "top and the bottom of the block."),
        margin="Wide empty black margins.",
        larangan="Dry stamped ink texture with tiny speckles in the white strokes. White on black only, no other colors.",
        risiko=["kurungan boleh dibaca sebagai huruf I / L", "tanda seru boleh hilang atau jadi huruf I",
                "anak panah boleh jadi tanda rawak"],
        jangan_salin=["ayat Life is Rad!", "susunan baris tepat rujukan"],
        qc=[("Huruf blok tebal lukis tangan, tepi tidak sekata", True),
            ("Kurungan tebal kasar di atas dan bawah blok", True),
            ("Perkataan kecil + anak panah pendek", True),
            ("Tanda seru selepas perkataan akhir", False),
            ("Tekstur cop kering berbintik", False),
            ("Blok tegak padat", False),
            ("Satu dakwat", False),
            ("Tiada teks lain", False)]),
})

# 28 Nov 2026 (sesi hab): BLOK["K4"]["rujukan"] focused-allen (IMG_5727) tidak dipakai; rujukan K4 kekal IMG_5764 (nifty-lovelace).
BLOK.update({
    "K30": dict(
        medium="sports script typography poster", gaya="flat vector hand-lettered", latar_warna="solid black",
        latar_isi=None, tepi="crisp clean vector edges", bentuk="one compact two-line lockup",
        condong="rises toward the right", sentuh="nest closely", margin="moderate black margins",
        huruf={"utama": dict(penuh="very large heavy connected sports script with thick even strokes, sharp angled "
                                   "cuts and a tall swash capital", ringkas="heavy connected sports script"),
               "sokongan": dict(penuh="large heavy connected sports script", ringkas="heavy connected sports script"),
               "penyambung": dict(penuh="small heavy connected sports script", ringkas="small connected sports script")},
        tertinggi=None, hierarki="Both words are the same large size, and the second line is shifted to the right.",
        hiasan="A long tapered swash tail sweeps from the end of the last word back under the bottom line.", sisi=None,
        hiasan_kotak=[dict(pada="bawah", nama="swash", frasa="a long tapered swash tail",
                           ayat="A long tapered swash tail sweeps under the bottom line")],
        tiada=["other colors", "outline", "texture"], ada="flat solid white strokes on a clean black background",
        sama_lebar=False,
        # SK05 v1.1 pada IMG_5852 (1200x900, melintang), 27 Nov 2026. Satu gambar.
        rujukan=dict(condong_darjah=12.5, tepi_pct=11.2, tepi_sisi_pct=12.3, tepi_atas_bawah_pct=9.4,
                     sumber="SK05 pada IMG_5852")),
    "K31": dict(
        medium="motivational typography poster", gaya="hand-lettered", latar_warna="solid black", latar_isi=None,
        tepi="a rough dry-brush texture", bentuk="one tight centered block", condong=None,
        sentuh="sit close together", margin="moderate black margins",
        huruf={"utama": dict(penuh="very large bold rough dry-brush capitals with a slight forward slant",
                             ringkas="rough dry-brush capitals"),
               "sokongan": dict(penuh="large bold rough dry-brush capitals", ringkas="rough dry-brush capitals"),
               "penyambung": dict(penuh="small lowercase brush script inside a thin outlined oval capsule",
                                  ringkas="small lowercase brush script")},
        tertinggi=None,
        hierarki="Main words are the largest, the large lines tilt slightly upward, and the small script word sits in its capsule.",
        hiasan=("Small hand-drawn doodles surround the block: a tiny crown above the top line, a few outline stars, "
                "a small heart, a smiley face, curved arrows and short sparkle dashes."), sisi=None,
        hiasan_kotak=[dict(pada="atas", nama="crown", frasa="a tiny hand-drawn crown doodle",
                           ayat="A tiny hand-drawn crown doodle sits above the top line")],
        hiasan_baki=("Small outline stars, a small heart, a smiley face, curved arrows and short sparkle dashes are "
                     "scattered around the block."),
        tiada=["other colors", "gray"], ada="solid white strokes on a clean black background", sama_lebar=False,
        # SK05 v1.1 pada IMG_5751 (630x630, segi empat), 27 Nov 2026. Condong 9.8 = garis dasar baris besar sahaja;
        # blok tegak, jadi kad tidak meminta SK01 memutar blok (condong=None).
        rujukan=dict(condong_darjah=9.8, tepi_pct=9.4, tepi_sisi_pct=17.6, tepi_atas_bawah_pct=9.4,
                     sumber="SK05 pada IMG_5751")),
    "K32": dict(
        medium="quirky typography poster", gaya="hand-drawn", latar_warna="solid black", latar_isi=None,
        tepi="a worn screen-print speckle texture", bentuk="one tall tight block in which every line is stretched to the block width",
        condong=None, sentuh="interlock like a puzzle", margin="moderate black margins",
        huruf={"utama": dict(penuh="very large quirky hand-drawn display capitals mixing tall condensed letters, "
                                   "curly hooked terminals and round ball ends", ringkas="quirky hand-drawn display capitals"),
               "sokongan": dict(penuh="large quirky hand-drawn display capitals with curly terminals",
                                ringkas="quirky display capitals with curly terminals"),
               "penyambung": dict(penuh="small hand-drawn capitals tucked tightly beside the big words",
                                  ringkas="small hand-drawn capitals")},
        tertinggi=None, hierarki="Each line has its own letter style and size, and the main words are the biggest.",
        hiasan="A few letters have playful curly swirls, and one long curved stroke underlines a main word.", sisi=None,
        hiasan_kotak=[], tiada=["other colors"], ada="white letters on a clean black background", sama_lebar=True,
        # SK05 v1.1 pada IMG_5739 (700x833), 27 Nov 2026. Blok tegak (condong 7.2 daripada garis lengkung), condong=None.
        rujukan=dict(condong_darjah=7.2, tepi_pct=8.6, tepi_sisi_pct=15.0, tepi_atas_bawah_pct=7.9,
                     sumber="SK05 pada IMG_5739")),
    "K33": dict(
        medium="stamped typography poster", gaya="hand-drawn", latar_warna="solid black", latar_isi=None,
        tepi="a dry stamped ink texture with tiny speckles", bentuk="one compact upright block", condong=None,
        sentuh="sit close together", margin="wide empty black margins",
        huruf={"utama": dict(penuh="very large chunky hand-drawn block capitals with slightly uneven edges",
                             ringkas="chunky hand-drawn block capitals"),
               "sokongan": dict(penuh="large chunky hand-drawn block capitals", ringkas="chunky hand-drawn block capitals"),
               "penyambung": dict(penuh="small chunky hand-drawn capitals", ringkas="small chunky hand-drawn capitals")},
        tertinggi=None, hierarki="The two main words are huge, and the small word tucks in beside a short arrow between them.",
        hiasan=("A short hand-drawn arrow points to the small word, and thick rough bracket strokes run along the "
                "top and the bottom of the block."), sisi=None,
        hiasan_kotak=[dict(pada="atas", nama="bracket", frasa="a thick rough hand-drawn bracket stroke",
                           ayat="A thick rough hand-drawn bracket stroke runs along the top of the block"),
                      dict(pada="bawah", nama="bracket", frasa="a thick rough hand-drawn bracket stroke",
                           ayat="A matching bracket stroke runs along the bottom of the block")],
        hiasan_baki="A short hand-drawn arrow points to the small word.",
        tiada=["other colors"], ada="white strokes on a clean black background", sama_lebar=False,
        # SK05 v1.1 pada IMG_5743 (800x800; latar cerah, dakwat gelap), 27 Nov 2026. Bingkai condong 4.8, blok tegak.
        rujukan=dict(condong_darjah=4.8, tepi_pct=15.3, tepi_sisi_pct=23.1, tepi_atas_bawah_pct=14.8,
                     sumber="SK05 pada IMG_5743")),
})



# ---------------------------------------------------------------------------------------------------------------
# Sesi exciting-sagan (larian v1.2 kedua): kad K9-K13 -> K40-K44, ayat Q F R O V -> Q g h i j (sesi hab, 28 Nov 2026).
# Gambar: IMG_5776, IMG_5777, IMG_5761, IMG_5762, IMG_5755. Batch raw/v12e-cpu (dahulu v12b-cpu).
AYAT.update({
    "Q": dict(nama="sederhana", laluan=2, ayat="Quiet Effort Builds Loud Results",
              baris=[("Quiet", "utama"), ("Effort Builds", "penyambung"), ("Loud", "sokongan"), ("Results", "utama")]),
    "g": dict(nama="pendek", laluan=1, ayat="Fewer Excuses Bigger Moves",
              baris=[("Fewer", "utama"), ("Excuses", "sokongan"), ("Bigger", "sokongan"), ("Moves", "utama")]),
    "h": dict(nama="sederhana", laluan=2, ayat="The Real Power Is Steady Progress",
              baris=[("The", "penyambung"), ("Real", "sokongan"), ("Power", "utama"), ("Is", "penyambung"),
                     ("Steady", "sokongan"), ("Progress", "utama")]),
    "i": dict(nama="pendek", laluan=1, ayat="Hold Loosely Love Deeply",
              baris=[("Hold", "sokongan"), ("Loosely", "utama"), ("Love", "sokongan"), ("Deeply", "utama")]),
    "j": dict(nama="sederhana", laluan=2, ayat="Make the Move or Miss Your Moment",
              baris=[("Make the", "sokongan"), ("Move", "utama"), ("or", "penyambung"), ("Miss", "utama"),
                     ("Your", "penyambung"), ("Moment", "sokongan")]),
})
KAD.update({
    "K40": dict(
        nama="Sans gergasi lusuh + jalur berus berlabel + skrip berus (putih atas hitam)", ref="IMG_5776", versi="v1.0 (27 Nov 2026; dibuat Claude daripada gambar; diluluskan pengguna 27 Nov 2026)",
        kelas="F2", dakwat=3, ruang_tepi=4, tekstur="bintik lusuh grunge", julat="4-7 perkataan",
        warna=dict(latar=("hitam", "#030302", "black"),
                   dakwat=[("putih pudar", "#f4f0ea", "white"), ("hijau limau", "#a6b71c", "lime green"),
                           ("hitam atas jalur", "#030302", "black")]),
        # peta_warna (27 Nov 2026, TINDAKAN PARAMETER Belajar SK): rujukan berwarna ikut baris (WORK putih, jalur IN SILENCE
        # hijau, SUCCESS hijau, jalur MAKE THE putih, NOISE hijau); anggaran ikut peranan: sans putih, skrip hijau, jalur
        # putih (huruf hitam di dalamnya = lubang latar), percikan putih. Hanya untuk varian berwarna; HP tidak memakainya.
        peta_warna=dict(utama=0, sokongan=1, penyambung=0, hiasan=0),
        medium="Bold distressed motivational typography poster, portrait.",
        latar="Solid black background.",
        susunan="All lines are stacked into one tight centered block; the lines sit close together.",
        huruf={"utama": ("upper", "huge heavy condensed bold sans-serif capitals", "white"),
               "sokongan": ("title", "large bold slanted brush script", "white"),
               "penyambung": ("upper", "bold black sans-serif capitals inside a rough white brush-stroke stripe", "black")},
        hierarki="The sans-serif words are the largest; the brush script word is large; the stripe words are medium.",
        hiasan="Short white burst strokes beside the stripe.",
        margin="Narrow black margins.",
        larangan="Gritty speckled distressed texture on the white letters. White on black only, no outline, no shadow.",
        risiko=["perkataan dalam jalur boleh jadi putih, bukan hitam", "skrip berus boleh salah eja",
                "garis percikan boleh dibaca sebagai huruf"],
        jangan_salin=["ayat Work in silence let your success make the noise", "baris kaki FOCUS BELIEVE ACHIEVE",
                      "bintang dan anak panah"],
        qc=[("Perkataan utama sans pekat sempit sangat besar", True),
            ("Perkataan penyambung hitam di dalam jalur berus putih", True),
            ("Perkataan sokongan skrip berus condong", True),
            ("Tekstur bintik lusuh pada huruf", False),
            ("Garis percikan pendek di sisi jalur", False),
            ("Blok rapat di tengah", False),
            ("Ruang tepi sempit", False),
            ("Hanya putih atas hitam", False)]),
    "K41": dict(
        nama="Sans pekat sempit lusuh bertindan (putih atas hitam)", ref="IMG_5777", versi="v1.0 (27 Nov 2026; dibuat Claude daripada gambar; diluluskan pengguna 27 Nov 2026)",
        kelas="F2", dakwat=3, ruang_tepi=10, tekstur="cetakan lusuh berbintik", julat="3-5 perkataan",
        warna=dict(latar=("hitam", "#030101", "black"),
                   dakwat=[("merah bata", "#cb4343", "brick red"), ("krim", "#dbc3a7", "cream"), ("hijau teal", "#496f6e", "teal")]),
        peta_warna=dict(baris="ikut baris: 1 merah, 2 krim, 3 teal, 4 merah"),
        medium="Bold distressed typography poster, portrait.",
        latar="Solid black background.",
        susunan="The lines are stacked into one tight centered block of nearly equal width; the whole block tilts slightly so each line rises to the right.",
        huruf={"utama": ("upper", "huge heavy condensed bold sans-serif capitals", "white"),
               "sokongan": ("upper", "large heavy condensed bold sans-serif capitals", "white"),
               "penyambung": ("upper", "large heavy condensed bold sans-serif capitals", "white")},
        hierarki="The first and last lines are the tallest.",
        hiasan="No ornaments, no icons.",
        margin="Moderate black margins.",
        larangan="Rough speckled distressed print texture on the white letters. White on black only, no outline, no shadow.",
        risiko=["baris boleh dipecah dua", "tekstur lusuh boleh memadam bahagian huruf"],
        jangan_salin=["ayat Stop dreaming start doing"],
        qc=[("Semua huruf besar sans pekat sempit", True),
            ("Baris bertindan rapat, lebar hampir sama", True),
            ("Baris pertama dan akhir paling tinggi", True),
            ("Tekstur cetakan lusuh berbintik", False),
            ("Blok condong sedikit naik ke kanan", False),
            ("Tiada hiasan", False),
            ("Ruang tepi sederhana", False),
            ("Hanya putih atas hitam", False)]),
    "K42": dict(
        nama="Sans italik pekat bertekstur + sengkang berus + sapuan bawah (putih atas hitam)", ref="IMG_5761", versi="v1.0 (27 Nov 2026; dibuat Claude daripada gambar; diluluskan pengguna 27 Nov 2026)",
        kelas="F2", dakwat=2, ruang_tepi=8, tekstur="grunge retak kasar", julat="4-7 perkataan",
        warna=dict(latar=("hitam arang", "#0a0605", "black"),
                   dakwat=[("putih kelabu", "#dbdbdb", "white"), ("oren", "#e15f09", "orange")]),
        peta_warna=dict(utama=1, sokongan=0, penyambung=0, hiasan=1),
        medium="Bold italic typography quote poster, portrait.",
        latar="Solid black background.",
        susunan="All lines are stacked into one tight centered block; the lines sit close together.",
        huruf={"utama": ("upper", "huge heavy italic condensed sans-serif capitals", "white"),
               "sokongan": ("upper", "large heavy italic condensed sans-serif capitals", "white"),
               "penyambung": ("upper", "small heavy italic sans-serif capitals", "white")},
        hierarki="Main words are the largest; the small words sit on their own short lines.",
        hiasan="Short rough brush dashes sit to the left and right of each small word; one long rough brush swoosh sweeps under the last line.",
        margin="Moderate black margins.",
        larangan="Rough cracked grunge texture on the white letters. White on black only, no outline, no shadow.",
        risiko=["sengkang berus boleh dibaca sebagai huruf", "perkataan kecil boleh hilang"],
        jangan_salin=["ayat The best revenge is massive success", "latar batu bertekstur dan cahaya oren"],
        qc=[("Huruf besar sans italik pekat sempit", True),
            ("Perkataan kecil pada baris sendiri dengan sengkang berus di kiri dan kanan", True),
            ("Satu sapuan berus panjang di bawah baris akhir", True),
            ("Tekstur grunge retak pada huruf", False),
            ("Blok rapat di tengah", False),
            ("Baris mendatar", False),
            ("Ruang tepi sederhana", False),
            ("Hanya putih atas hitam", False)]),
    "K43": dict(
        nama="Huruf tangan gemuk melantun + kilat dalam huruf (hitam atas putih)", ref="IMG_5762", versi="v1.1 (28 Nov 2026: ciri bertaut bukan teras lagi, keputusan pengguna; v1.0 27 Nov 2026 dibuat Claude daripada gambar, diluluskan pengguna)",
        kelas="F1", dakwat=1, ruang_tepi=18, tekstur="tiada (rata)", julat="3-5 perkataan",
        warna=dict(latar=("putih", "#fcfcfc", "white"), dakwat=[("hitam", "#1d1c1c", "black")]),
        medium="Hand-lettered quote poster, portrait.",
        latar="Solid black background.",
        susunan="All lines are stacked into one tight centered block; letters of neighbouring lines touch and interlock.",
        huruf={"utama": ("upper", "very large chunky bold quirky hand-drawn capitals with a bouncy baseline and small black shine marks inside the strokes", "white"),
               "sokongan": ("upper", "large chunky bold quirky hand-drawn capitals with a bouncy baseline and small black shine marks inside the strokes", "white"),
               "penyambung": ("upper", "large chunky bold quirky hand-drawn capitals", "white")},
        hierarki="Long words are stretched to fill the block width.",
        hiasan="Three short white dash strokes burst out beside the left and right ends of the block.",
        margin="Wide black margins.",
        larangan="Flat solid white strokes. White on black only, no outline, no texture.",
        risiko=["huruf campur besar / kecil (ciri gaya rujukan): G1 menyemak huruf, bentuk besar / kecil ialah gaya",
                "kilat hitam dalam huruf boleh memecah huruf", "huruf bertaut boleh menggabung perkataan"],
        jangan_salin=["ayat Expect nothing appreciate everything", "pecahan EVERY / THING"],
        qc=[("Huruf tangan gemuk, garis dasar melantun", True),
            ("Kilat kecil di dalam strok huruf", True),
            ("Huruf antara baris bersentuh / bertaut", False),  # K12 v1.1: bukan teras lagi (keputusan pengguna 28 Nov 2026; tiada model CPU berjaya)
            ("Garis sengkang pendek di sisi blok", False),
            ("Perkataan panjang mengisi lebar blok", False),
            ("Tiada condong", False),
            ("Ruang tepi lebar", False),
            ("Satu dakwat rata, tiada tekstur", False)]),
    "K44": dict(
        nama="Sans pekat sempit lusuh + tanda petik besar + anak panah (putih atas hitam)", ref="IMG_5755", versi="v1.0 (27 Nov 2026; dibuat Claude daripada gambar; diluluskan pengguna 27 Nov 2026)",
        kelas="F2", dakwat=3, ruang_tepi=6, tekstur="bintik lusuh grunge", julat="5-8 perkataan",
        warna=dict(latar=("putih", "#fbfbf9", "white"),
                   dakwat=[("hitam", "#070605", "black"), ("kuning mustard", "#e1bb5c", "mustard yellow")]),
        peta_warna=dict(utama=0, sokongan=0, penyambung=0, hiasan=1),
        medium="Bold distressed typography quote poster, portrait.",
        latar="Solid black background.",
        susunan="All lines are stacked into one tight centered block; the lines sit close together.",
        huruf={"utama": ("upper", "huge heavy condensed bold sans-serif capitals", "white"),
               "sokongan": ("upper", "large heavy condensed bold sans-serif capitals", "white"),
               "penyambung": ("upper", "small heavy condensed sans-serif capitals", "white")},
        hierarki="Main words are the largest; the small words sit on their own short lines.",
        hiasan="Each small word sits between two thick white arrow-shaped bars that point toward it; two big rough quotation-mark shapes sit behind the block, one at the top left and one at the bottom right.",
        margin="Moderate black margins.",
        larangan="Gritty speckled distressed texture on the white letters. White on black only, no outline, no shadow.",
        risiko=["tanda petik boleh dibaca sebagai teks", "bar anak panah boleh menutup perkataan kecil",
                "jalur berus kuning di belakang perkataan utama rujukan TIDAK dijana (hitam putih; dipersetujui pengguna 27 Nov 2026)"],
        jangan_salin=["ayat Take the risk or lose the chance", "tera air Adobe Stock"],
        qc=[("Huruf besar sans pekat sempit", True),
            ("Perkataan kecil di antara dua bar anak panah", True),
            ("Dua tanda petik besar di sudut kiri atas dan kanan bawah", True),
            ("Tekstur bintik lusuh pada huruf", False),
            ("Blok rapat di tengah", False),
            ("Baris mendatar", False),
            ("Ruang tepi sederhana", False),
            ("Hanya putih atas hitam", False)]),
})
BLOK.update({
    "K40": dict(
        medium="motivational typography poster", gaya="bold distressed", latar_warna="solid black", latar_isi=None,
        tepi="a gritty speckled distressed texture", bentuk="one tight block", condong=None, sentuh="sit close together",
        margin="narrow black margins",
        huruf={"utama": dict(penuh="huge heavy condensed bold sans-serif capitals", ringkas="heavy condensed sans-serif capitals"),
               "sokongan": dict(penuh="large bold slanted brush script", ringkas="bold brush script"),
               "penyambung": dict(bekas="rough solid white brush-stroke stripe", nama="stripe",
                                  dalam="bold black sans-serif capitals")},
        tertinggi=None, hierarki="The sans-serif words are the largest, and the brush script word is large.", hiasan=None,
        sisi=dict(nama="burst", frasa="three short white burst strokes"), hiasan_kotak=[],
        tiada=["gray", "outline", "shadow"], ada="gritty speckled fills on a clean black background", sama_lebar=False,
        # SK05 pada IMG_5776 (1024x1536), 27 Nov 2026. Condong SK05 7.9 TIDAK dipakai: garis dasar huruf mendatar,
        # yang condong hanya jalur berus; kad menyatakan tiada condong. Ruang tepi termasuk garis percikan.
        rujukan=dict(tepi_pct=2.0, tepi_sisi_pct=3.2, tepi_atas_bawah_pct=2.0, sumber="SK05 pada IMG_5776")),
    "K41": dict(
        medium="typography poster", gaya="bold distressed", latar_warna="solid black", latar_isi=None,
        tepi="a rough speckled distressed print texture", bentuk="one tight block of nearly equal width",
        condong="tilts slightly so each line rises toward the right", sentuh="sit close together",
        margin="moderate black margins",
        huruf={"utama": dict(penuh="huge heavy condensed bold sans-serif capitals", ringkas="heavy condensed sans-serif capitals"),
               "sokongan": dict(penuh="large heavy condensed bold sans-serif capitals", ringkas="heavy condensed sans-serif capitals"),
               "penyambung": dict(penuh="large heavy condensed bold sans-serif capitals", ringkas="heavy condensed sans-serif capitals")},
        tertinggi=None, hierarki="The first and last lines are the tallest.", hiasan=None, sisi=None, hiasan_kotak=[],
        tiada=["gray", "outline", "shadow", "ornaments"], ada="rough textured fills on a clean black background",
        sama_lebar=False,
        # SK05 pada IMG_5777 (736x1104), 27 Nov 2026. Satu gambar.
        rujukan=dict(condong_darjah=5.8, tepi_pct=9.7, tepi_sisi_pct=10.8, tepi_atas_bawah_pct=9.8,
                     sumber="SK05 pada IMG_5777")),
    "K42": dict(
        medium="typography quote poster", gaya="bold italic", latar_warna="solid black", latar_isi=None,
        tepi="a rough cracked grunge texture", bentuk="one tight block", condong=None, sentuh="sit close together",
        margin="moderate black margins",
        huruf={"utama": dict(penuh="huge heavy italic condensed sans-serif capitals", ringkas="heavy italic condensed capitals"),
               "sokongan": dict(penuh="large heavy italic condensed sans-serif capitals", ringkas="heavy italic condensed capitals"),
               "penyambung": dict(penuh="small heavy italic sans-serif capitals", ringkas="small italic capitals")},
        tertinggi=None, hierarki="Main words are the largest, and the small words sit on their own short lines.",
        hiasan="Short rough white brush dashes sit to the left and right of each small word, and one long rough brush swoosh sweeps under the last line.",
        sisi=None,
        hiasan_kotak=[dict(pada="bawah", nama="swoosh", frasa="a long rough white brush swoosh",
                           ayat="One long rough white brush swoosh sweeps under the last line")],
        hiasan_baki="Short rough white brush dashes sit to the left and right of each small word.",
        tiada=["gray", "outline", "shadow"], ada="rough textured fills on a clean black background", sama_lebar=False),
    "K43": dict(
        medium="hand-lettered quote poster", gaya="hand-drawn", latar_warna="solid black", latar_isi=None,
        tepi="flat solid white strokes", bentuk="one tight block", condong=None, sentuh="touch and interlock",
        margin="wide black margins",
        huruf={"utama": dict(penuh="very large chunky bold quirky hand-drawn capitals with a bouncy baseline and small black shine marks inside the strokes",
                             ringkas="chunky quirky hand-drawn capitals"),
               "sokongan": dict(penuh="large chunky bold quirky hand-drawn capitals with a bouncy baseline and small black shine marks inside the strokes",
                                ringkas="chunky quirky hand-drawn capitals"),
               "penyambung": dict(penuh="large chunky bold quirky hand-drawn capitals", ringkas="chunky quirky hand-drawn capitals")},
        tertinggi=None, hierarki="Long words are stretched to fill the block width.",
        hiasan="Three short white dash strokes burst out beside the left and right ends of the block.", sisi=None,
        hiasan_kotak=[], tiada=["gray", "outline", "texture"], ada="flat solid white strokes on a clean black background",
        sama_lebar=False,
        # SK05 pada IMG_5762 (828x820, segi empat sama), 27 Nov 2026. Blok 532x709 (nisbah 0.75 = 3:4); dipadan ke
        # 768x1024 dengan lebar blok 64.3% -> ruang tepi 17.9% semua sisi (dikira, bukan diteka). Tiada condong.
        rujukan=dict(condong_darjah=0.0, tepi_pct=17.9, tepi_sisi_pct=17.9, tepi_atas_bawah_pct=17.9,
                     sumber="SK05 pada IMG_5762, dipadan ke 3:4")),
    "K44": dict(
        medium="typography quote poster", gaya="bold distressed", latar_warna="solid black", latar_isi=None,
        tepi="a gritty speckled distressed texture", bentuk="one tight block", condong=None, sentuh="sit close together",
        margin="moderate black margins",
        huruf={"utama": dict(penuh="huge heavy condensed bold sans-serif capitals", ringkas="heavy condensed sans-serif capitals"),
               "sokongan": dict(penuh="large heavy condensed bold sans-serif capitals", ringkas="heavy condensed sans-serif capitals"),
               "penyambung": dict(penuh="small heavy condensed sans-serif capitals", ringkas="small condensed capitals")},
        tertinggi=None, hierarki="Main words are the largest, and the small words sit on their own short lines.",
        hiasan="Each small word sits between two thick white arrow-shaped bars that point toward it, and two big rough quotation-mark shapes sit behind the block, one at the top left and one at the bottom right.",
        sisi=None,
        hiasan_kotak=[dict(pada="atas", nama="quote mark", frasa="a big rough opening quotation-mark shape at the top left",
                           ayat="A big rough opening quotation-mark shape sits at the top left")],
        hiasan_baki="Each small word sits between two thick white arrow-shaped bars that point toward it, and a big rough closing quotation-mark shape sits at the bottom right.",
        tiada=["gray", "outline", "shadow"], ada="gritty textured fills on a clean black background", sama_lebar=False,
        # SK05 pada IMG_5755 (622x1000), 27 Nov 2026. Latar cerah bertekstur (kelabu rata 5.4%): bukti lemah.
        # Ruang tepi termasuk tanda petik. Tiada condong.
        rujukan=dict(condong_darjah=0.0, tepi_pct=4.6, tepi_sisi_pct=10.0, tepi_atas_bawah_pct=4.6,
                     sumber="SK05 pada IMG_5755 (latar bertekstur)")),
})



# ---------------------------------------------------------------------------------------------------------------
# Sesi focused-faraday: kad K9-K13 -> K50-K54, ayat R Q T S -> k m n p (A kekal) (sesi hab, 28 Nov 2026).
# Gambar: IMG_5840, IMG_5793, IMG_5789, IMG_5786, IMG_5791 (IMG_5840 dan IMG_5793 juga kad K22 dan K23 sesi nifty-lovelace).
# Batch raw/v12-cpu-k50k54 (dahulu v12-cpu-k9k13).
AYAT.update({
    "k": dict(nama="pendek", laluan=1, ayat="Hold your ground",
              baris=[("Hold", "utama"), ("your", "penyambung"), ("ground", "sokongan")]),
    "m": dict(nama="pendek", laluan=1, ayat="Do The Work Quietly",
              baris=[("Do The", "sokongan"), ("Work", "utama"), ("Quietly", "sokongan")]),
    "A": dict(nama="pendek", laluan=1, ayat="Doubt Loses To Action",
              baris=[("Doubt", "utama"), ("Loses To", "penyambung"), ("Action", "utama")]),
    "n": dict(nama="pendek", laluan=1, ayat="Effort Today Freedom Tomorrow",
              baris=[("Effort", "utama"), ("Today", "penyambung"), ("Freedom", "utama"), ("Tomorrow", "sokongan")]),
    "p": dict(nama="sederhana", laluan=2, ayat="Steady Hands Build Strong Lives",
              baris=[("Steady", "sokongan"), ("Hands", "utama"), ("Build", "penyambung"), ("Strong", "sokongan"),
                     ("Lives", "utama")]),
})
KAD.update({
    "K50": dict(
        nama="Skrip berus tebal bertingkat + swash garis bawah (putih atas hitam)", ref="IMG_5840",
        snc="belum", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F1", dakwat=1, ruang_tepi=11, tekstur="tiada", julat="2-5 perkataan",
        warna=dict(latar=("hitam", "#101010", "black"), dakwat=[("putih", "#ffffff", "white")]),
        warna_asal="latar #101010, dakwat #ffffff",
        medium="Hand-lettered brush script quote poster, portrait.",
        latar="Solid black background.",
        susunan=("Three short lines are stacked into one tight centered block; each line is offset slightly from "
                 "the one above and the lines nest closely."),
        huruf={"utama": ("title", "very large heavy bold brush script with a big swash capital", "white"),
               "sokongan": ("lower", "large heavy bold connected brush script", "white"),
               "penyambung": ("lower", "smaller heavy bold connected brush script", "white")},
        hierarki="The first and last lines are the largest; the small middle word tucks in between them.",
        hiasan="Long swash tails extend from the first and last letters; one long swash underline sweeps under the last line.",
        margin="Wide black margins.",
        larangan="White on black only, no other colors, no outline, no shadow.",
        risiko=["swash boleh dibaca sebagai huruf tambahan", "skrip bersambung huruf kecil: salah ejaan lebih tinggi",
                "perkataan kecil boleh hilang"],
        jangan_salin=["ayat Know your worth", "susunan baris tepat rujukan"],
        qc=[("Semua perkataan dalam skrip berus tebal bersambung", True),
            ("Tiga baris bertingkat dalam satu blok rapat di tengah", True),
            ("Satu swash panjang di bawah baris akhir", True),
            ("Huruf awal besar dengan swash", False),
            ("Ekor swash keluar dari huruf awal dan akhir", False),
            ("Perkataan kecil diselit antara baris besar", False),
            ("Putih satu warna atas hitam rata", False),
            ("Tiada bayang, tiada garis luar", False)]),
    "K51": dict(
        nama="Blok sans pekat sempit rata penuh lebar, satu perkataan gergasi (lusuh calar)", ref="IMG_5793",
        snc="belum", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=6, tekstur="lusuh calar sederhana", julat="3-7 perkataan",
        warna=dict(latar=("hitam", "#0b0b0b", "black"), dakwat=[("putih", "#f4f4f2", "white")]),
        warna_asal="latar karang #dd6155, dakwat hitam #0b0303 (songsang dalam hitam putih)",
        medium="Bold typographic quote poster, portrait.",
        latar="Solid black background.",
        susunan="Every line is stretched to the same full width, forming one tight justified block; lines sit very close together.",
        huruf={"utama": ("upper", "huge heavy condensed bold sans-serif capitals", "white"),
               "sokongan": ("upper", "heavy condensed bold sans-serif capitals", "white"),
               "penyambung": ("upper", "heavy condensed bold sans-serif capitals", "white")},
        hierarki="All lines share the same width, so the short middle word has by far the tallest letters.",
        hiasan="No icons, no illustrations.",
        margin="Moderate black margins.",
        larangan="White on black only, no other colors, no outline, no shadow.",
        kemasan="Tekstur calar lusuh oleh SK06 (AI jana rata).",
        risiko=["baris rapat boleh menggabung perkataan", "perkataan gergasi boleh terpotong di tepi"],
        jangan_salin=["ayat Follow your plan not your mood", "struktur ayat X YOUR Y NOT YOUR Z", "tera air rujukan"],
        qc=[("Semua huruf besar sans pekat sempit tinggi (condensed), bukan lebar", True),
            ("Setiap baris sama lebar (blok rata kiri-kanan)", True),
            ("Satu perkataan gergasi paling tinggi di tengah", True),
            ("Jarak baris sangat rapat", False),
            ("Tiada condong atau lengkung", False),
            ("Tiada hiasan", False),
            ("Satu warna dakwat atas latar rata", False),
            ("Ruang tepi sederhana sekata", False)]),
    "K52": dict(
        nama="Sans pekat sempit condong + baris kecil + jalur amaran + bar gelembung cakap", ref="IMG_5789",
        snc="belum", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=3, tekstur="lusuh grunge sederhana", julat="3-6 perkataan",
        warna=dict(latar=("hitam", "#010101", "black"), dakwat=[("putih", "#fbfbfb", "white")]),
        warna_asal="latar #010101, dakwat putih #fbfbfb + kuning #fcc206 (hitam putih: semua putih)",
        medium="Bold typographic quote poster, portrait.",
        latar="Solid black background.",
        susunan=("One tight block of three lines; the top and bottom lines fill the full block width, the small "
                 "middle line sits between them; the whole block tilts slightly so each line rises to the right."),
        huruf={"utama": ("upper", "huge tall heavy condensed bold sans-serif capitals", "white"),
               "sokongan": ("upper", "heavy condensed bold sans-serif capitals", "white"),
               "penyambung": ("upper", "small bold condensed sans-serif capitals", "white")},
        hierarki="The bottom line is the tallest; the middle line is small.",
        hiasan=("Short white diagonal hazard stripes sit to the left of the small middle line; a thin white "
                "speech-bubble bar with a small pointed tail runs under the last line."),
        margin="Narrow black margins.",
        larangan="White on black only, no other colors, no outline, no shadow.",
        kemasan="Tekstur grunge lusuh oleh SK06; warna kuning asal hanya untuk varian C kelak.",
        risiko=["jalur amaran boleh jadi huruf rawak", "bar gelembung boleh membawa teks rawak",
                "perkataan tinggi boleh terpotong di tepi bila diputar"],
        jangan_salin=["ayat Impossible is just an opinion", "struktur X IS JUST AN Y", "noktah besar selepas perkataan akhir"],
        qc=[("Semua huruf besar sans pekat sempit", True),
            ("Baris atas dan bawah penuh lebar, baris tengah kecil", True),
            ("Baris akhir paling tinggi", True),
            ("Jalur amaran pendek di sisi baris kecil", False),
            ("Bar gelembung cakap di bawah baris akhir", False),
            ("Seluruh blok condong naik ke kanan", False),
            ("Satu warna dakwat atas latar rata", False),
            ("Ruang tepi sempit", False)]),
    "K53": dict(
        nama="Poster vintaj bertingkat: sans pekat + reben + garis pembahagi + bintang", ref="IMG_5786",
        snc="belum", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=4, tekstur="lusuh cetakan halus", julat="3-6 perkataan",
        warna=dict(latar=("hitam", "#0b0b0a", "black"), dakwat=[("putih", "#f4f4f2", "white")]),
        warna_asal="latar krim #dec9a9, dakwat hitam #0b0b0a + merah #8c1207 (songsang dalam hitam putih)",
        medium="Vintage typographic motivational poster, portrait.",
        latar="Solid black background.",
        susunan=("A tall centered column of stacked lines of equal width, separated by thin horizontal rules; "
                 "a thin double rule with a small star in the middle sits at the very top."),
        huruf={"utama": ("upper", "huge heavy condensed bold sans-serif capitals", "white"),
               "sokongan": ("upper", "medium bold sans-serif capitals between two thin white rules", "white"),
               "penyambung": ("upper", "bold black sans-serif capitals inside a wide solid white ribbon banner with notched ends", "black")},
        hierarki="Main words are huge and fill the column width; the banner and the small line are much smaller.",
        hiasan="A short rough white brush stroke sits under the bottom line.",
        margin="Narrow black margins.",
        larangan="White on black only, no other colors, no outline, no shadow.",
        kemasan="Tekstur cetakan lusuh halus oleh SK06; anak panah chevron dan grid titik rujukan ditangguh (tidak dijana).",
        risiko=["reben boleh membawa teks rawak", "garis pembahagi boleh memotong huruf", "bintang boleh jadi huruf"],
        jangan_salin=["ayat Discipline builds habits ... systems", "kotak chevron berteks", "grid titik"],
        qc=[("Huruf besar sans pekat sempit gergasi untuk perkataan utama", True),
            ("Perkataan penyambung hitam dalam reben putih bertakuk", True),
            ("Baris dipisah garis mendatar nipis; garis berganda dengan bintang di atas", True),
            ("Lajur tegak sama lebar di tengah", False),
            ("Baris sokongan kecil diapit dua garis nipis", False),
            ("Coretan berus pendek di bawah baris akhir", False),
            ("Satu warna dakwat atas latar rata", False),
            ("Tiada teks rawak dalam reben / hiasan", False)]),
    "K54": dict(
        nama="Blok sans pekat rata penuh lebar, baris sangat rapat (semburan butir)", ref="IMG_5791",
        snc="belum", versi="v1.0 (27 Nov 2026; diluluskan pengguna 28 Nov 2026)",
        kelas="F2", dakwat=1, ruang_tepi=2, tekstur="butir semburan kasar", julat="4-8 perkataan",
        warna=dict(latar=("hitam", "#0b0b0b", "black"), dakwat=[("putih", "#f4f4f2", "white")]),
        warna_asal="latar kuning #feba01, dakwat hitam #191106 (songsang dalam hitam putih)",
        medium="Bold typographic quote poster, portrait.",
        latar="Solid black background.",
        susunan=("Every line is stretched to the same full width, forming one tall tight justified block that fills "
                 "almost the whole poster; there is almost no gap between the lines."),
        huruf={"utama": ("upper", "huge heavy condensed bold sans-serif capitals", "white"),
               "sokongan": ("upper", "heavy condensed bold sans-serif capitals", "white"),
               "penyambung": ("upper", "heavy condensed bold sans-serif capitals", "white")},
        hierarki="All lines share the same width, so shorter words have taller letters.",
        hiasan="No icons, no illustrations.",
        margin="Narrow black margins at the top and bottom, slightly wider at the sides.",
        larangan="White on black only, no other colors, no outline, no shadow.",
        kemasan="Tekstur butir semburan kasar oleh SK06 (AI jana rata). Hampir K10; beza: blok penuh tinggi, tekstur semburan.",
        risiko=["baris rapat boleh menggabung perkataan", "huruf boleh terpotong di tepi"],
        jangan_salin=["ayat I'm not in danger I am the danger (petikan terkenal)", "susunan baris tepat rujukan"],
        qc=[("Semua huruf besar sans pekat sempit tinggi (condensed), bukan lebar", True),
            ("Setiap baris sama lebar (blok rata kiri-kanan)", True),
            ("Blok mengisi hampir seluruh tinggi poster, baris hampir bersentuh", True),
            ("Perkataan pendek lebih tinggi", False),
            ("Tiada condong atau lengkung", False),
            ("Tiada hiasan", False),
            ("Satu warna dakwat atas latar rata", False),
            ("Ruang tepi sisi lebih luas daripada atas / bawah", False)]),
})
BLOK.update({
    "K50": dict(
        medium="brush script quote poster", gaya="hand-lettered", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean edges", bentuk="one tight block of staggered lines", condong=None, sentuh="nest closely",
        margin="wide empty black margins",
        huruf={"utama": dict(penuh="very large heavy bold brush script with a big swash capital",
                             ringkas="heavy bold brush script"),
               "sokongan": dict(penuh="large heavy bold connected brush script", ringkas="heavy bold brush script"),
               "penyambung": dict(penuh="smaller heavy bold connected brush script",
                                  ringkas="small heavy bold brush script")},
        tertinggi=None, hierarki="The first and last lines are the largest, and the small middle word tucks in between them.",
        hiasan=("Long swash tails extend from the first and last letters, and one long swash underline sweeps under "
                "the last line."), sisi=None,
        hiasan_kotak=[dict(pada="bawah", nama="swash", frasa="a long swash underline",
                           ayat="One long swash underline sweeps under the last line")],
        hiasan_baki="Long swash tails extend from the first and last letters.",
        tiada=["other colors", "outline", "shadow"], ada="solid white strokes on a clean black background",
        sama_lebar=False,
        rujukan=dict(condong_darjah=1.9, tepi_pct=11.0, tepi_sisi_pct=11.0, tepi_atas_bawah_pct=13.2,
                     sumber="SK05 pada IMG_5840 (736x981)")),
    "K51": dict(
        medium="typographic quote poster", gaya="bold", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean edges",
        bentuk="one tight justified block in which every line is stretched to the same full width",
        condong=None, sentuh="sit very close together", margin="moderate black margins",
        huruf={"utama": dict(penuh="huge heavy condensed bold sans-serif capitals",
                             ringkas="heavy condensed sans-serif capitals"),
               "sokongan": _SANS, "penyambung": _SANS},
        tertinggi=None, hierarki="All lines share the same width, so the short middle word has by far the tallest letters.",
        hiasan=None, sisi=None, hiasan_kotak=[], tiada=["gray", "outline", "shadow", "icons"],
        ada="flat solid white letters on a clean black background", sama_lebar=True,
        rujukan=dict(condong_darjah=0.0, tepi_pct=5.7, tepi_sisi_pct=8.0, tepi_atas_bawah_pct=5.7,
                     sumber="SK05 pada IMG_5793 dipotong ke poster karang (792x1114)",
                     tekstur=dict(jenis="calar", lubang_dakwat=0.0271, lebar_blok=664,
                                  sumber="SK06 --ukur-tekstur --songsang pada IMG_5793_poster.png (v1.4)",
                                  had=["calar diukur sebagai pecahan lubang sahaja; arah / panjang calar ditetapkan prosedur"]))),
    "K52": dict(
        medium="typographic quote poster", gaya="bold condensed", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean edges", bentuk="one tight block",
        condong="tilts slightly so each line rises toward the right", sentuh="sit close together",
        margin="narrow black margins",
        huruf={"utama": dict(penuh="huge tall heavy condensed bold sans-serif capitals that fill the full block width",
                             ringkas="tall heavy condensed sans-serif capitals"),
               "sokongan": _SANS,
               "penyambung": dict(penuh="small bold condensed sans-serif capitals",
                                  ringkas="small bold condensed sans-serif capitals")},
        tertinggi="akhir", hierarki="The middle line is small.",
        hiasan=("Short white diagonal hazard stripes sit to the left of the small middle line, and a thin white "
                "speech-bubble bar with a small pointed tail runs under the last line."), sisi=None,
        hiasan_kotak=[dict(pada="bawah", nama="bar", frasa="a thin white speech-bubble bar with a small pointed tail",
                           ayat="A thin white speech-bubble bar with a small pointed tail runs under the last line")],
        hiasan_baki="Short white diagonal hazard stripes sit to the left of the small middle line.",
        tiada=["gray", "outline", "shadow"], ada="flat solid white shapes on a clean black background",
        sama_lebar=False,
        rujukan=dict(condong_darjah=4.5, tepi_pct=3.0, tepi_sisi_pct=7.7, tepi_atas_bawah_pct=3.0,
                     sumber="SK05 pada IMG_5789 dipotong ke kad hitam (602x853)")),
    "K53": dict(
        medium="motivational typographic poster", gaya="vintage", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean edges",
        bentuk="one tall centered column of equal-width lines separated by thin horizontal white rules",
        condong=None, sentuh=None, margin="narrow black margins",
        huruf={"utama": dict(penuh="huge heavy condensed bold sans-serif capitals",
                             ringkas="heavy condensed sans-serif capitals"),
               "sokongan": dict(penuh="medium bold sans-serif capitals between two thin white rules",
                                ringkas="medium bold sans-serif capitals"),
               "penyambung": dict(bekas="wide solid white ribbon banner with notched ends", nama="banner",
                                  dalam="bold black sans-serif capitals")},
        tertinggi=None, hierarki="Main words are huge and fill the column width, and the banner and the small line are much smaller.",
        hiasan=("A thin double rule with a small star in the middle sits at the very top, and a short rough white "
                "brush stroke sits under the bottom line."), sisi=None,
        hiasan_kotak=[dict(pada="atas", nama="rule", frasa="a thin double rule with a small star in the middle",
                           ayat="A thin double rule with a small star in the middle sits at the very top"),
                      dict(pada="bawah", nama="stroke", frasa="a short rough white brush stroke",
                           ayat="A short rough white brush stroke sits under the bottom line")],
        hiasan_baki="Thin horizontal white rules separate the lines.",
        tiada=["other colors", "outline"], ada="one white ink on a clean black background", sama_lebar=True,
        rujukan=dict(condong_darjah=0.0, tepi_pct=1.6, tepi_sisi_pct=4.6, tepi_atas_bawah_pct=1.6,
                     sumber="SK05 pada IMG_5786 (1024x1535; garis pembahagi hampir ke tepi)")),
    "K54": dict(
        medium="typographic quote poster", gaya="bold", latar_warna="solid black", latar_isi=None,
        tepi="crisp clean edges",
        bentuk="one tall tight justified block in which every line is stretched to the same full width",
        condong=None, sentuh="almost touch, with no gap between them", margin="narrow black margins",
        huruf={"utama": dict(penuh="huge heavy condensed bold sans-serif capitals",
                             ringkas="heavy condensed sans-serif capitals"),
               "sokongan": _SANS, "penyambung": _SANS},
        tertinggi=None, hierarki="All lines share the same width, so shorter words have taller letters.",
        hiasan=None, sisi=None, hiasan_kotak=[], tiada=["gray", "outline", "shadow", "icons"],
        ada="flat solid white letters on a clean black background", sama_lebar=True,
        rujukan=dict(condong_darjah=0.0, tepi_pct=2.0, tepi_sisi_pct=11.7, tepi_atas_bawah_pct=2.0,
                     sumber="SK05 pada IMG_5791 (440x694)",
                     tekstur=dict(jenis="semburan", lubang_dakwat=0.106, lebar_blok=333,
                                  sumber="SK06 --ukur-tekstur --songsang pada IMG_5791.jpg (v1.4)",
                                  had=["JPEG 440x694: bintik bawah 1 px tidak diukur"]))),
})


def _muat_kad_decode():
    """Enjin v1.2 (28 Nov 2026): draf kad daripada rekod decode (skrip/SK11_frasa.py, decode/kad/*.json) yang ada 'id'
    dan 'lulus': true didaftar sebagai kad. Kad tulisan tangan di atas tidak ditimpa."""
    import glob
    import json
    import os
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "decode", "kad", "*.json"))):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        kid = d.get("id")
        if not kid or not d.get("lulus") or kid in KAD:
            continue
        k, b = dict(d["kad"]), dict(d["blok"])
        k["huruf"] = {r: tuple(v) for r, v in k["huruf"].items()}
        k["qc"] = [tuple(x) for x in k.get("qc", [])]
        if b.get("ukuran"):
            b["ukuran"] = {r: tuple(v) for r, v in b["ukuran"].items()}
        KAD[kid], BLOK[kid] = k, b


_muat_kad_decode()


def kes(teks, k):
    return {"upper": teks.upper(), "lower": teks.lower(), "title": teks.title(), "asal": teks}[k]


ORD = ["first", "second", "third", "fourth", "fifth", "sixth"]
LABEL = {"utama": "large", "sokongan": "medium", "penyambung": "small"}


WARNA_LAIN = re.compile(r"\b(?:(?:golden|mustard|dark|light|pale|warm|deep|bright|antique|charcoal) )*"
                        r"(yellow|gold|golden|mustard|cream|ivory|beige|gray|grey|red|orange|pink|blue|navy|green|"
                        r"teal|purple|brown|tan|silver)\b", re.I)


def terang(k):
    """Latar kad cerah (luminans > 128)? Kad begini ditukar polariti dalam mod hp: latar hitam, dakwat putih."""
    h = k["warna"]["latar"][1].lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.299 * r + 0.587 * g + 0.114 * b > 128


def kotak_hp(f):
    """Peranan dalam kotak (mod hp, kad latar cerah): huruf hitam di dalam kotak putih (standard, langkah 1)."""
    i = f.find(" inside ")
    return f if i < 0 else re.sub(r"\bwhite\b", "black", f[:i]) + re.sub(r"\bblack\b", "white", f[i:])


def hitam_putih(teks, k):
    """Tukar frasa kad kepada hitam putih: semua dakwat = white, latar = black, tiada kelabu, tiada bayang."""
    teks = re.sub(r",? with an? [a-z ]*\b(?:gray|grey|dark)\b[a-z ]*shadow", "", teks)
    teks = re.sub(r"Only [^.]*\.\s*", "", teks)
    nama = {w[2] for w in k["warna"]["dakwat"]} | {k["warna"]["latar"][2]}
    if terang(k):  # kad latar cerah (K9, K11, K12; 27 Nov 2026): latar -> black, dakwat -> white (polariti hp tetap)
        lat = k["warna"]["latar"][2]
        tukar = {lat: "black", "black": "white", "white": "black"}
        pola = "|".join(sorted(map(re.escape, tukar), key=len, reverse=True))
        teks = re.sub(rf"\b({pola})\b", lambda m: (lambda g: g.capitalize() if m.group(1)[0].isupper() else g)(
            tukar[m.group(1).lower()]), teks, flags=re.I)
        nama = nama - {lat}
    for n in sorted(nama - {"white", "black"}, key=len, reverse=True):
        ganti = "black" if "black" in n or n == k["warna"]["latar"][2] else "white"   # latar sentiasa hitam
        teks = teks.replace(n, ganti).replace(n.capitalize(), ganti.capitalize())
    teks = WARNA_LAIN.sub("white", teks)
    return re.sub(r"\b(white|black)(?:,? (?:and )?\1\b)+", r"\1", teks, flags=re.I)


def bina(kid, aid, drop=(), mod="hp"):
    """Rangka 9 bahagian. Bentuk huruf setiap peranan diterangkan sekali; setiap baris hanya membawa label peranan.
    mod="hp" (lalai): hitam putih sahaja. mod="warna": nama warna kad masuk prompt (pembina v1.0, ujian lama)."""
    k, a = KAD[kid], AYAT[aid]
    if mod == "hp":
        if terang(k):
            hh = {}
            for r, (kes_, f, w) in k["huruf"].items():
                f2 = kotak_hp(hitam_putih(f, k))
                hh[r] = (kes_, f2, "black" if " inside " in f2 else "white")
        else:
            hh = {r: (kes_, hitam_putih(f, k), "black" if w == "black" else "white")
                  for r, (kes_, f, w) in k["huruf"].items()}
        k = dict(k, huruf=hh,
                 **{f: hitam_putih(k[f], k) for f in ("medium", "latar", "susunan", "hierarki", "hiasan", "margin",
                                                      "larangan")})
        if "on black only" not in k["larangan"].lower():  # kad satu dakwat sudah ada had ini; prompt kekal seperti diuji
            k["larangan"] = (k["larangan"].strip() + " Black and white only, no gray" +
                             ("." if "no shadow" in k["larangan"].lower() else ", no shadow.")).strip()
    n = len(a["baris"])
    used = [r for r in ("utama", "sokongan", "penyambung") if any(r == b[1] for b in a["baris"])]
    gaya = " ".join(f"{LABEL[r].capitalize()} words: {k['huruf'][r][1]}" +
                    ("" if k["huruf"][r][2] in k["huruf"][r][1] else f", {k['huruf'][r][2]}") + "." for r in used)
    lines, quotes = [], []
    for i, (t, r) in enumerate(a["baris"]):
        q = kes(t, k["huruf"][r][0])
        quotes.append(q)
        lines.append(f'{ORD[i]} line "{q}" ({LABEL[r]})')
    words = ["one", "two", "three", "four", "five", "six"][n - 1]
    teks = f"The text reads exactly, {words} lines: " + ", ".join(lines) + "."
    parts = [("medium", k["medium"]), ("latar", k["latar"]), ("susunan", k["susunan"]), ("teks", teks),
             ("gaya", gaya), ("hierarki", k["hierarki"]), ("hiasan", k["hiasan"]), ("margin", k["margin"]),
             ("larangan", k["larangan"]), ("tail", TAIL)]
    return " ".join(v for n, v in parts if n not in drop), quotes


def semak(prompt, quotes, spec, mod="hp"):
    err = []
    if mod == "hp" and WARNA_LAIN.search(re.sub(r'"[^"]*"|no gray', "", prompt)):
        err.append("ada nama warna selain black / white: " + WARNA_LAIN.search(re.sub(r'"[^"]*"|no gray', "", prompt)).group(0))
    for q in quotes:
        if prompt.count(f'"{q}"') != 1:
            err.append(f"petikan {q!r} bukan sekali")
    if " ".join(quotes).lower().split() != spec.lower().split():
        err.append("petikan tidak sama dengan Spesifikasi Teks")
    if re.search(r"#[0-9a-fA-F]{3,6}|\d", prompt):
        err.append("ada angka / hex")
    if len(prompt.split()) > 170:
        err.append("terlalu panjang")
    return err


def main(out, mod="hp"):
    rows = []
    for kid in KAD:
        for aid in AYAT:
            p, q = bina(kid, aid, mod=mod)
            e = semak(p, q, AYAT[aid]["ayat"], mod)
            rows.append(dict(id=f"{kid}{aid}", kad=kid, ayat=aid, laluan=AYAT[aid]["laluan"], prompt=p, petikan=q,
                             kata=len(p.split()), pembina=VERSI_PEMBINA if mod == "hp" else "v1.0", mod=mod,
                             w=768, h=1024, semak=e or "lulus"))
            if e:
                print(kid, aid, e)
    json.dump(rows, open(out, "w"), indent=1, ensure_ascii=False)
    print(len(rows), "prompt;", "kata min/maks", min(r["kata"] for r in rows), max(r["kata"] for r in rows))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "hp")
