"""Kamus gaya (Design v1.3, 30 Nov 2026, keputusan pengguna): senarai tetap jawapan untuk BORANG RESIPI setiap upload.

Sebab: design yang di-upload berjenis-jenis. Skrip ukur (SK09) hanya yakin pada huruf sans terasing; gaya lain
(skrip, reben, hiasan, ikon) hanya boleh dihuraikan dengan mata. Dahulu huraian mata ditulis sebagai ayat bebas
(Bahasa Melayu), dan ada yang hilang atau bocor ke prompt (IMG_5775: label tidak sampai; 'WHERE' bocor).
Kini mata MEMILIH kod daripada kamus ini. Setiap kod ada:
  nama    = nama Bahasa Melayu untuk borang dan dashboard
  frasa   = frasa Inggeris untuk prompt (None = tiada frasa)
  laluan  = bagaimana ciri itu ditiru:
              "prompt"   frasa masuk prompt melalui kad (SK11);
              "anggaran" masuk prompt sebagai frasa yang LEBIH UMUM (ciri khususnya tidak disebut);
              "skrip"    dibuat skrip pembetulan 5b selepas jana (bukan diminta dalam prompt);
              "belum"    belum ada laluan (tiada frasa teruji dan tiada skrip);
              "tekstur"  v1.1 (1 Dis 2026): TIDAK masuk prompt; direkod sebagai resipi tekstur dalam kad (jenis = kod ini,
                         kekuatan dan tempat = SK13) dan dipasang selepas jana oleh SK06 (langkah 6 / Cetak v1)
              "kemasan"  dibuat skrip langkah 6 daripada resipi kad: warna (SK17 + SK07), bayang dalam strok (SK08)
              "luar"     di luar skop Design v1.3 (hitam putih, lettering sahaja): ikon, warna, bayang
  cari    = corak (regex) frasa itu dalam kad; dipakai untuk (a) menyemak ciri itu SAMPAI ke draf kad, dan
            (b) mengumpul bukti: imej QC bagi kad yang mengandungi frasa itu, lulus / jumlah bagi setiap model.
Bukti = "imej yang kadnya mengandungi frasa itu lulus QC A": ia BUKAN ujian khusus ciri itu. Bukti lemah.

Kod jenis huruf dan rawatan bermula daripada kod tab Etsy (data/etsy/designs.txt, 130 design rujukan) dan jadual
JENIS SK11. Entri baharu: tambah di sini dengan frasa calon dan laluan "belum"; naik ke "prompt" selepas diuji.

Guna: python3 kamus.py            senarai kamus dengan bukti setiap model
      python3 kamus.py --borang   senarai ringkas untuk mengisi borang
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSI = "kamus v1.7"  # v1.7 (23 Dis 2026, IMG_5778a / K65, diluluskan pengguna): + EKR, HSK dan pada = "huruf" (ayat hiasan yang melekat pada huruf: blok hiasan + hiasan_baki). v1.6 (2 Dis 2026, gabung cawangan laughing-einstein ke induk, keputusan pengguna): LN, LK, LKB, BTG laluan prompt (IMG_5846 / K62, QC mata v13-k62b); TSB kekal nama G (dahulu SMB di laughing-einstein). v1.5 (1 Dis 2026, keputusan pengguna): W2, LCR, BYG laluan "kemasan" (SK17 + SK07 + SK08, langkah 6), bukan luar skop. v1.4 (1 Dis 2026): + 15 kod daripada ujian liputan (LGK, SLK, TGK, RBA, PNL, BKS, KBL, PTK, JLR, GTK, EKB, TKC, LCR, FTO; lihat decode/liputan/). v1.3: v1.3 (1 Dis 2026, gabungan cawangan): laluan "tekstur" (KSR + 5 kod tekstur -> SK13 + SK06; dahulu "v1.1" sesi cuba-buat-guna) + STN, TSB, TTS laluan skrip SK15 (dahulu "v1.1 / v1.2" sesi charming-pascal). TSB = tepi semburan (dahulu SMB dalam sesi charming-pascal; SMB kekal = bintik semburan halus, tekstur). LK prompt + SK16, TR skrip SK14
MODEL = ("moss", "ernie", "klein3", "zturbo", "klein4b")

# (kumpulan, kod, nama, frasa, laluan, cari, kelas SK11 / catatan)
_E = [
    # ---- susunan
    ("susunan", "BT", "baris bertindan dalam satu blok", "lines stacked in one tight block", "prompt", r"tight block|stacked", None),
    ("susunan", "SD", "skrip dominan (beberapa kata skrip besar)", "lines stacked in one tight block", "prompt", r"tight block|stacked", None),
    ("susunan", "RB", "reben / sapuan bertindan (kata berselang dalam bekas)", "lines stacked in one tight block", "prompt", r"tight block|stacked", None),
    ("susunan", "IT", "ikon di tengah, teks di sekeliling", None, "luar", None, "ikon di luar skop"),
    ("susunan", "IA", "ikon di atas, teks di bawah", None, "luar", None, "ikon di luar skop"),
    ("susunan", "LN", "lencana / perisai / bulatan", "a round badge", "prompt", r"round badge",
     "v1.3 (1 Dis 2026, IMG_5846): baris pertama / akhir ikut bulatan = frasa LK / LKB setiap baris (SK11 lengkung_baris); perisai belum; QC mata v13-k62b: bentuk bulat MOSS 2 / 2, klein3 2 / 2, ERNIE lukis bulatan bergaris (rujukan tiada garis)"),
    # v1.4 (1 Dis 2026, ujian liputan 39 gambar upload): kod baharu supaya decode boleh MENCATAT ciri ini; laluan belum dibina.
    ("susunan", "LGK", "teks mengikut bulatan (melingkar di atas dan di bawah)", "text set on a circular path around the center", "belum", r"circular path", "v1.4: IMG_5846"),
    ("susunan", "SLK", "baris saling mengisi: huruf diherot / dibesarkan mengisi satu bentuk padat (interlock, warp)", "words interlock tightly, letters stretched and squeezed to fill one compact shape", "belum", r"interlock", "v1.4: IMG_5739, IMG_5745, IMG_5762, IMG_5727"),
    # ---- jenis huruf (kelas = teks yang difahami SK11._nama)
    ("huruf", "SP", "sans pekat / padat", "heavy sans-serif capitals", "prompt", r"sans-serif", "sans pekat"),
    ("huruf", "SPS", "sans pekat sempit (condensed, cth. poster blok sama lebar)", "heavy condensed sans-serif capitals", "anggaran",
     r"condensed[^\"]{0,20}sans-serif", "sans pekat sempit"),   # v1.1 (1 Dis 2026, K57: 'condensed' hilang dengan SP)
    ("huruf", "SL", "sans lebar", "wide sans-serif capitals", "anggaran", r"sans-serif", "sans lebar"),
    ("huruf", "SB", "sans bulat", "rounded bold sans-serif capitals", "anggaran", r"sans-serif", "sans bulat"),
    ("huruf", "sn", "sans kecil (kata sambung)", "small sans-serif capitals", "prompt", r"small[^\"]{0,40}sans-serif|smaller[^\"]{0,40}sans-serif", "sans kecil"),
    ("huruf", "SLB", "slab serif", "slab serif capitals", "anggaran", r"(?<!sans-)serif", "serif slab"),
    ("huruf", "SRF", "serif", "serif letters", "prompt", r"(?<!sans-)serif", "serif"),
    ("huruf", "VAR", "varsity / blok kolej", "varsity block capitals", "anggaran", r"block (letters|capitals)", "blok varsity"),
    ("huruf", "SKR", "skrip berus", "brush script lettering", "prompt", r"script", "skrip berus"),
    ("huruf", "SKT", "skrip tebal licin", "bold script lettering", "prompt", r"script", "skrip tebal"),
    ("huruf", "SKN", "skrip nipis / monoline", "monoline script lettering", "prompt", r"monoline", "skrip monoline"),
    ("huruf", "BC", "berus condong (huruf besar berus)", "slanted brush lettering", "anggaran", r"script|brush", "skrip berus condong"),
    ("huruf", "HT", "huruf lukisan tangan", "hand-drawn letters", "prompt", r"hand-drawn", "lukisan tangan"),
    ("huruf", "MRK", "marker", "marker lettering", "prompt", r"marker", "marker"),
    ("huruf", "PTG", "huruf potong kertas", "cut-paper block letters", "prompt", r"cut-paper|cut paper", "huruf potong"),
    ("huruf", "GMK", "huruf besar gemuk membulat", "chunky rounded block letters", "prompt", r"chunky", "huruf besar gemuk"),
    ("huruf", "WST", "serif berhias (vintage / western)", "decorative vintage serif capitals", "anggaran", r"vintage|western|Victorian", "serif berhias"),
    ("huruf", "GRL", "huruf garis luar / garis berkembar / berhias garis dalam", "outlined capitals with inline strokes", "belum", r"outlined (letters|capitals)|inline", "huruf garis luar"),
    # ---- rawatan baris (diterbitkan daripada borang garis: arah, garis_dasar, condong, saiz)
    ("rawatan", "LR", "lurus mendatar", None, "prompt", r".", None),
    ("rawatan", "NK", "naik ke kanan, ricih (huruf kekal tegak)", None, "skrip", None, "SK01 v1.2 mericih SELURUH blok ikut sudut rujukan; sudut berlainan bagi setiap baris belum disokong"),
    ("rawatan", "PT", "naik ke kanan, putar (huruf ikut condong)", "tilts slightly so each line rises toward the right", "prompt", r"tilt", None),
    ("rawatan", "NKT", "naik ke kanan (ricih atau putar tidak pasti: skrip)", None, "skrip", None, "ikut jenis condong blok"),
    ("rawatan", "TRN", "turun ke kanan", None, "belum", None, None),
    ("rawatan", "LK", "melengkung ke atas", "bent into an arch along the top of an invisible circle", "prompt", r"arch",
     "v1.3 (1 Dis 2026): diukur SK09 v1.7 (cara bulatan); lengkung lembut = 'arched gently upward' (SK11); QC mata v13-k62b: lengkung muncul MOSS 2 / 2, klein3 2 / 2, ERNIE 0 / 2 (bukti lemah); dahulu (G) teruji 30 Nov 2026 v13-k55r-lk: 'arched gently upward' muncul 9/9, baki skrip 5b SK16 bila kad ada rujukan.lengkung_baris1_pct"),
    ("rawatan", "LKB", "melengkung ke bawah", "bent into a smile-shaped curve along the bottom of an invisible circle", "prompt",
     r"curved (gently )?downward|smile-shaped", "v1.3 (1 Dis 2026): diukur SK09 v1.7 (cara bulatan); lengkung lembut = 'curved gently downward' (SK11); QC mata v13-k62b: lengkung muncul MOSS 2 / 2, klein3 2 / 2, ERNIE 0 / 2 (bukti lemah)"),
    ("rawatan", "TR", "huruf mengecil / membesar ke kanan (tirus)", "letters getting smaller toward the right", "skrip", r"getting (smaller|larger)", "diukur SK09; frasa diuji 30 Nov 2026 v13-k55r-lk: ERNIE tirus -10 hingga -26 (tanpa frasa kira-kira 0), MOSS / Klein3 tiada kesan; skrip 5b SK14 (1 Dis 2026) bila kad ada rujukan.tirus_baris1_pct"),
    ("rawatan", "TS", "garis dasar tidak sekata (melantun)", "bouncy uneven baseline", "prompt", r"bouncy|uneven baseline", None),
    ("rawatan", "IT", "huruf italik (condong ke kanan)", "leaning to the right", "prompt", r"leaning|slanted|italic", None),
    ("rawatan", "STN", "huruf stensil (celah jambatan memecah huruf)", "stencil-cut capitals with thin gaps (bridges) splitting each letter", "skrip", r"stencil", "v1.1: IMG_5891; frasa 'stencil' tidak muncul pada K58v 0/9 (MOSS, ERNIE, Klein3); dibuat SK15 v1.0 (langkah 6)"),
    ("rawatan", "TGK", "kata diputar menegak (dibaca ke atas)", "rotated vertically, reading upward", "belum", r"rotated vertically", "v1.4: IMG_5739"),
    # ---- bekas (kata di dalam bentuk)
    ("bekas", "LBL", "label pejal segi empat kecil", "small solid white rectangular label", "prompt", r"rectangular label", "label"),
    ("bekas", "KTK", "kotak pejal", "solid white rectangular box", "prompt", r"solid white (rectangular )?box|full-width solid white box", "box"),
    ("bekas", "SPB", "sapuan berus pejal (tepi kasar)", "rough solid white brush-stroke stripe", "prompt", r"brush-stroke stripe|brush-painted edges", "stripe"),
    ("bekas", "RBN", "reben bertakuk", "white ribbon banner with notched ends", "prompt", r"ribbon banner", "banner"),
    ("bekas", "RBL", "reben / label melengkung", "curved white banner", "belum", r"curved (white )?banner", "banner"),
    ("bekas", "KTG", "kotak garis luar", "thin outlined box", "belum", r"outlined box", "box"),
    ("bekas", "PIL", "pil (hujung bulat)", "solid white pill-shaped label", "belum", r"pill", "label"),
    ("bekas", "RBA", "reben / kotak berbentuk anak panah atau bucu serong", "arrow-shaped solid banner", "belum", r"arrow-shaped", "v1.4: IMG_5755, IMG_5786"),
    ("bekas", "PNL", "panel pejal di belakang SELURUH blok", "the whole block sits on one solid rectangular panel", "belum", r"rectangular panel", "v1.4: IMG_5793"),
    ("bekas", "BKS", "bingkai garis tebal mengelilingi blok (penuh atau separa)", "a thick line frame around the block", "belum", r"line frame", "v1.4: IMG_5743"),
    ("bekas", "KBL", "kontur tebal mengelilingi seluruh blok (gaya pelekat)", "one thick outline wrapping the whole lettering block like a sticker", "belum", r"like a sticker", "v1.4: IMG_5745"),
    # ---- hiasan
    ("hiasan", "PRC", "garis percikan / kilau pendek di sisi", "three short white sparkle strokes", "prompt", r"sparkle strokes|burst strokes", "sisi"),
    ("hiasan", "SNR", "sinar / sunburst", "a fan of short white sunburst rays", "prompt", r"sunburst", "atas"),
    ("hiasan", "SWS", "swash / ekor huruf panjang", "a long curved swash underline", "prompt", r"swash", "bawah"),
    # v1.7 (23 Dis 2026, IMG_5778a): ayat penuh, dipakai dengan pada = "huruf" (bukan kotak berasingan).
    ("hiasan", "EKR", "ekor swash keluar dari huruf pertama dan akhir kata besar",
     "long curled swash tails extend from the first and last letters of the large words and sweep into the gaps beside the small words",
     "prompt", r"swash tails extend from the first", "huruf"),
    ("hiasan", "HSK", "huruf pertama skrip besar, selebihnya huruf besar kecil",
     "the first letter of the top line is a tall looping script capital that hangs down into the line below",
     "anggaran", r"tall looping script capital", "huruf"),
    ("hiasan", "GRB", "sapuan berus di bawah", "a long dry brush stroke underline", "prompt", r"brush stroke underline|brush swoosh|brush swash", "bawah"),
    ("hiasan", "SPS", "sapuan berus pendek di sisi", "short rough white brush strokes", "prompt", r"short rough white brush stroke|bracket stroke", "sisi"),
    ("hiasan", "GRS", "garis pembahagi / rule", "a thin double rule", "prompt", r"double rule|thin solid white bar", "atas"),
    ("hiasan", "HTI", "hati bertabur", "small white hearts of different sizes scattered on both sides of the block", "prompt", r"hearts", "latar"),
    ("hiasan", "BTG", "bintang kecil", "small white four-pointed sparkle stars", "prompt", r"sparkle stars|\bstars?\b", "sekeliling"),
    ("hiasan", "TTK", "titik / bintik", "small white dots", "belum", r"\bdots\b", "sisi"),
    ("hiasan", "CVR", "chevron / anak panah", "small white chevrons", "belum", r"chevron", "sisi"),
    ("hiasan", "FLR", "flourish berhias", "a symmetrical Victorian flourish ornament", "prompt", r"flourish", "atas"),
    ("hiasan", "TTS", "titisan cat menitis di bawah huruf", "small paint drips running down from the bottom of some letters", "skrip", r"drips?", "bawah; dibuat SK15 v1.0 (langkah 6) kerana prompt gagal 18/18"),
    ("hiasan", "PTK", "tanda petik besar", "two oversized quotation marks", "belum", r"quotation marks", "v1.4: IMG_5755"),
    ("hiasan", "JLR", "jalur serong (hazard)", "short diagonal hazard stripes", "belum", r"hazard stripes", "v1.4: IMG_5789"),
    ("hiasan", "GTK", "grid titik (halftone)", "a small grid of dots", "belum", r"grid of dots", "v1.4: IMG_5786"),
    ("hiasan", "EKB", "garis / ekor belon ucapan", "a speech-bubble tail line", "belum", r"speech-bubble", "v1.4: IMG_5789"),
    ("hiasan", "TKC", "teks kecil tambahan berbilang baris (tagline / perenggan)", "a small tagline in plain capitals", "belum", r"tagline", "v1.4: IMG_5786, IMG_5727, IMG_5751"),
    # ---- ikon
    ("ikon", "IKN", "ikon / ilustrasi", None, "luar", None, "Design v1.3 lettering sahaja"),
    ("ikon", "IGH", "ikon mengganti huruf atau titik huruf", None, "luar", None, "Design v1.3 lettering sahaja"),
    # ---- kesan dan warna
    ("kesan", "RATA", "rata (tiada kesan)", "flat fills", "prompt", r"flat|clean", None),
    ("kesan", "TPK", "tepi huruf kasar (berus kering)", "rough dry-brush edges", "prompt", r"rough|dry[- ]brush", "ikut ukuran tepi strok SK09"),
    ("kesan", "KSR", "tekstur grunge (bintik kasar berkelompok dalam huruf / kotak)", None, "tekstur", None, "SK13 ukur, SK06 pasang"),
    ("kesan", "SMB", "semburan / bintik halus (spray)", None, "tekstur", None, "SK13 ukur, SK06 pasang"),
    ("kesan", "CLR", "calar (garis halus) + bintik lusuh", None, "tekstur", None, "SK13 ukur, SK06 pasang"),
    ("kesan", "LSH", "cetakan lusuh (worn print, tompok besar pudar)", None, "tekstur", None, "SK13 ukur, SK06 pasang"),
    ("kesan", "KPR", "kapur (chalk)", None, "tekstur", None, "SK13 ukur, SK06 pasang"),
    ("kesan", "BTR", "butir halus (grain)", None, "tekstur", None, "SK13 ukur, SK06 pasang"),
    ("kesan", "TSB", "tepi semburan cat lembut kabur + kabus overspray (BUKAN tepi kasar berus)", "soft fuzzy spray-paint edges with a fine overspray mist around the letters", "skrip", r"spray", "v1.1: IMG_5891; SK09 tepi_strok membaca tepi ini sebagai 'kasar' (frasa salah 'rough textured edges'); dibuat SK15 v1.0 (langkah 6)"),
    ("kesan", "BYG", "bayang (dalam huruf atau di bawah)", None, "kemasan", None, "SK08 --ukur pada gambar upload; hanya bayang DALAM strok (dua tona); bayang jatuh / lembut belum"),
    ("kesan", "GRD", "gradien warna dalam huruf", None, "luar", None, "warna: workflow Warna v1"),
    ("kesan", "LTR", "latar bertekstur / bergambar", None, "luar", None, "v1.3 latar hitam rata"),
    ("kesan", "LCR", "latar cerah, dakwat gelap (polariti songsang)", None, "kemasan", None, "AI jana putih atas hitam; SK07 menukar latar dan dakwat ikut resipi warna SK17 (langkah 6)"),
    ("kesan", "FTO", "gambar ialah FOTO poster (bingkai, meja, perspektif), bukan fail rata", None, "luar", None, "v1.4: potong dahulu sebelum decode; ukuran tekstur dan tepi tidak boleh dipercayai. IMG_5727, IMG_5764"),
    ("warna", "W1", "satu warna dakwat", None, "prompt", r".", "v1.3 hitam putih"),
    ("warna", "W2", "dua warna dakwat atau lebih (peranan warna)", None, "kemasan", None, "SK17 ukur warna setiap peranan, SK07 warnakan selepas jana (langkah 6)"),
]
KAMUS = {(g, k): dict(kumpulan=g, kod=k, nama=n, frasa=f, laluan=l, cari=c, catatan=x) for g, k, n, f, l, c, x in _E}
# v1.1: kod tekstur -> (jenis tekstur SK06, kata untuk medan 'tekstur' kad yang dibaca SK06.tekstur_kad)
TEKSTUR = {"KSR": ("grunge", "grunge"), "SMB": ("semburan", "bintik semburan"), "CLR": ("calar", "calar"),
           "LSH": ("worn", "lusuh"), "KPR": ("chalk", "kapur"), "BTR": ("grain", "butir")}
for _k, (_j, _t) in TEKSTUR.items():
    KAMUS[("kesan", _k)].update(sk06=_j, kad=_t)
KUMPULAN = ("susunan", "huruf", "rawatan", "bekas", "hiasan", "ikon", "kesan", "warna")


def entri(kumpulan, kod):
    return KAMUS.get((kumpulan, kod))


# ---------------------------------------------------------------- borang resipi
def rawatan_daripada_garis(akhir, jenis_blok=None):
    """Kod rawatan satu kata daripada nilai akhir borang garis (arah, garis_dasar, condong, saiz)."""
    a = akhir or {}
    r = []
    if a.get("arah") == "naik ke kanan":
        r.append({"ricih": "NK", "putar": "PT"}.get(a.get("condong"), "NKT"))
    elif a.get("arah") == "turun ke kanan":
        r.append("TRN")
    r.append({"melengkung ke atas": "LK", "melengkung ke bawah": "LKB", "tidak sekata": "TS"}.get(a.get("garis_dasar")))
    if a.get("saiz") in ("mengecil ke kanan", "membesar ke kanan"):
        r.append("TR")
    r = [x for x in r if x]
    return r or ["LR"]


def sahkan(mata):
    """Semak borang resipi dalam fail mata. Pulang senarai ralat (kosong = lengkap dan semua kod ada dalam kamus)."""
    err = []
    rs = mata.get("resipi")
    if not rs:
        return ["tiada 'resipi' (susunan, hiasan, ikon, kesan, warna)"]
    if not entri("susunan", rs.get("susunan")):
        err.append("susunan '%s' tiada dalam kamus" % rs.get("susunan"))
    for kump in ("hiasan", "ikon", "kesan"):
        for h in rs.get(kump) or []:
            kod = h["kod"] if isinstance(h, dict) else h
            if not entri(kump, kod):
                err.append("%s '%s' tiada dalam kamus" % (kump, kod))
    if not entri("warna", rs.get("warna")):
        err.append("warna '%s' tiada dalam kamus" % rs.get("warna"))
    for i, k in enumerate(mata.get("kata") or []):
        kr = k.get("resipi") or {}
        if not entri("huruf", kr.get("huruf")):
            err.append("kata %d %s: huruf '%s' tiada dalam kamus" % (i + 1, k.get("teks"), kr.get("huruf")))
        if kr.get("bekas") and not entri("bekas", kr["bekas"]):
            err.append("kata %d %s: bekas '%s' tiada dalam kamus" % (i + 1, k.get("teks"), kr["bekas"]))
        for t in kr.get("tambahan") or []:
            if not entri("rawatan", t):
                err.append("kata %d %s: rawatan '%s' tiada dalam kamus" % (i + 1, k.get("teks"), t))
    return err


def terbit_mata(mata):
    """Medan mata yang dibaca SK11 (kelas setiap kata, bekas_peranan, blok_mata) diterbitkan daripada resipi, HANYA
    bila medan itu belum diisi tangan: kad yang sudah lulus tidak berubah. Pulang (mata baharu, senarai yang diterbitkan)."""
    m = json.loads(json.dumps(mata))
    terbit = []
    rs = m.get("resipi") or {}
    for k in m.get("kata") or []:
        kr = k.get("resipi") or {}
        e = entri("huruf", kr.get("huruf"))
        if e and not k.get("kelas"):
            k["kelas"] = e["catatan"]
            terbit.append("kelas %s = %s" % (k["teks"], e["catatan"]))
        b = entri("bekas", kr.get("bekas")) if kr.get("bekas") else None
        if b and b["laluan"] == "prompt" and k.get("peranan"):
            bp = m.setdefault("bekas_peranan", {})
            if k["peranan"] not in bp:
                bp[k["peranan"]] = dict(bekas=b["frasa"], nama=b["catatan"], dalam="small heavy black sans-serif capitals"
                                        if kr.get("huruf") in ("sn", "SP", "SL", "SB") else "heavy black lettering")
                terbit.append("bekas_peranan %s = %s" % (k["peranan"], b["frasa"]))
    bm = m.setdefault("blok_mata", {})
    baki = []                            # v1.7: ayat hiasan tanpa kotak (pada = "huruf")
    ayat_hiasan = []                     # v1.3: semua hiasan dalam satu ayat (dahulu hanya yang pertama; 'sekeliling' hilang)
    for h in rs.get("hiasan") or []:
        e = entri("hiasan", h["kod"])
        if not e or not (e["laluan"] == "prompt" or (e["laluan"] == "anggaran" and h.get("pada") == "huruf")):
            continue
        pada = h.get("pada") or e["catatan"]
        satu = e["frasa"].startswith(("a ", "an ", "one "))
        if pada == "sisi" and "sisi" not in bm:
            bm["sisi"] = dict(nama=e["frasa"].split()[-2] if "strokes" in e["frasa"] else "mark", frasa=e["frasa"])
            terbit.append("sisi = " + e["frasa"])
        elif pada in ("atas", "bawah", "bawah utama") and not any(x.get("kod") == h["kod"] for x in bm.get("hiasan_kotak") or []):
            tempat_ = {"atas": "above the first line", "bawah": "below the last line", "bawah utama": "just below the main word"}[pada]
            # v1.3: frasa jamak ('small white hearts ...') dahulu jadi 'One small white hearts ... underlines the last line'
            ayat = ("One %s %s the %s line" % (e["frasa"].split(" ", 1)[1], "underlines" if pada == "bawah" else "sits above",
                                                "last" if pada == "bawah" else "first")) if satu and pada != "bawah utama" \
                else "%s %s" % ((e["frasa"].split(" scattered")[0] if pada == "bawah utama" else e["frasa"])[:1].upper() +
                                (e["frasa"].split(" scattered")[0] if pada == "bawah utama" else e["frasa"])[1:], tempat_)
            if pada != "bawah utama":
                bm.setdefault("hiasan_kotak", []).append(dict(pada=pada, nama=e["frasa"].split()[-1], frasa=e["frasa"], ayat=ayat, kod=h["kod"]))
            ayat_hiasan.append(ayat)
            terbit.append("hiasan %s = %s" % (pada, e["frasa"]))
        elif pada == "sekeliling":
            ayat_hiasan.append("%s scattered around the lettering" % (e["frasa"][:1].upper() + e["frasa"][1:]))
            terbit.append("hiasan sekeliling = " + e["frasa"])
        elif pada == "huruf":                # v1.7: tiada kotak sendiri; klein3 membaca hiasan_baki, model lain membaca hiasan
            ayat = e["frasa"][:1].upper() + e["frasa"][1:]
            ayat_hiasan.append(ayat)
            baki.append(ayat + ".")
            terbit.append("hiasan huruf = " + e["frasa"])
        elif pada == "latar" and not bm.get("latar_isi"):
            bm["latar_isi"] = e["frasa"]
            terbit.append("latar_isi = " + e["frasa"])
    if ayat_hiasan and not bm.get("hiasan"):
        bm["hiasan"] = "; ".join(ayat_hiasan[:1] + [a[:1].lower() + a[1:] for a in ayat_hiasan[1:]]) + "."
    if baki and not bm.get("hiasan_baki"):
        bm["hiasan_baki"] = " ".join(baki)
    if not bm:
        m.pop("blok_mata")
    return m, terbit


# ---------------------------------------------------------------- bukti dan semakan boleh tiru
_BUKTI = None


def bukti():
    """{(kumpulan, kod): {model: [lulus, jumlah], 'kad': [...]}} daripada kad.BLOK dan rekod QC A (qc/*.json)."""
    global _BUKTI
    if _BUKTI is not None:
        return _BUKTI
    sys.path.insert(0, str(HERE))
    import kad
    teks = {kid: json.dumps(b, ensure_ascii=False) for kid, b in kad.BLOK.items()}
    qc = {}                                                    # kid -> model -> [lulus, jumlah]
    for f in sorted((HERE / "qc").glob("*.json")):
        try:
            d = json.loads(f.read_text())
        except ValueError:
            continue
        if not isinstance(d, dict):
            continue
        for batch, v in d.items():
            if not isinstance(v, dict):
                continue
            for model, imej in v.items():
                if not isinstance(imej, dict):
                    continue
                for iid, r in imej.items():
                    mm = re.match(r"(K\d+)[A-Za-z]_s\d+", iid)
                    if mm and isinstance(r, list) and r and isinstance(r[0], bool):
                        x = qc.setdefault(mm.group(1), {}).setdefault(model, [0, 0])
                        x[0] += int(r[0])
                        x[1] += 1
    out = {}
    for kunci, e in KAMUS.items():
        if not e["cari"] or e["laluan"] not in ("prompt", "anggaran"):
            continue
        kads = [kid for kid, t in teks.items() if re.search(e["cari"], t)]
        b = {"kad": kads}
        for kid in kads:
            for model, (l, j) in qc.get(kid, {}).items():
                x = b.setdefault(model, [0, 0])
                x[0] += l
                x[1] += j
        out[kunci] = b
    _BUKTI = out
    return out


def _tahap(e, model, sampai):
    """Status satu item bagi satu model."""
    if e["laluan"] == "luar":
        return "luar skop", e["catatan"] or ""
    if e["laluan"] == "skrip":
        return "skrip 5b", e["catatan"] or ""
    if e["laluan"] == "kemasan":
        return "skrip langkah 6", e["catatan"] or ""
    if e["laluan"] == "tekstur":
        return "skrip SK06", "resipi tekstur dalam kad (SK13), dipasang selepas jana (SK06)"
    if e["laluan"] == "belum":
        return "belum", e["catatan"] or "tiada frasa teruji"
    if sampai is False:
        return "HILANG", "frasa tidak sampai ke draf kad"
    l, j = bukti().get((e["kumpulan"], e["kod"]), {}).get(model, [0, 0])
    asas = "anggaran" if e["laluan"] == "anggaran" else "teruji"
    if j == 0:
        return ("anggaran" if asas == "anggaran" else "belum diuji"), "tiada imej QC bagi model ini"
    if j < 4:
        return asas + " (sedikit)", "%d / %d imej lulus" % (l, j)
    return (asas if l / j >= 0.5 else "lemah"), "%d / %d imej lulus" % (l, j)


def item_resipi(rekod):
    """Senarai item unik resipi satu gambar: [(kumpulan, kod, pada kata mana)]. rekod = rekod decode (ada 'mata' dan 'kata')."""
    mata = rekod.get("mata") or {}
    rs = mata.get("resipi") or {}
    item = {}

    def tambah(kump, kod, di):
        if kod:
            item.setdefault((kump, kod), [])
            if di and di not in item[(kump, kod)]:
                item[(kump, kod)].append(di)

    tambah("susunan", rs.get("susunan"), None)
    akhir = {k["teks"]: k.get("garis_akhir") for k in rekod.get("kata") or []}
    for k in mata.get("kata") or []:
        kr = k.get("resipi") or {}
        tambah("huruf", kr.get("huruf"), k["teks"])
        if kr.get("bekas"):
            tambah("bekas", kr["bekas"], k["teks"])
        for r in rawatan_daripada_garis(akhir.get(k["teks"]) or k.get("mata")) + list(kr.get("tambahan") or []):
            if r != "LR":
                tambah("rawatan", r, k["teks"])
    for kump in ("hiasan", "ikon", "kesan"):
        for h in rs.get(kump) or []:
            tambah(kump, h["kod"] if isinstance(h, dict) else h, (h.get("pada") if isinstance(h, dict) else None))
    tambah("warna", rs.get("warna"), None)
    return item


def tiru(rekod, draf, model=("moss", "ernie", "klein3")):
    """Semakan BOLEH TIRU sebelum jana: setiap item resipi -> status bagi setiap model.
    draf = draf kad SK11 (dict) atau None; dipakai untuk menyemak frasa itu SAMPAI ke kad."""
    teks_draf = json.dumps((draf or {}).get("blok") or {}, ensure_ascii=False) if draf else None
    baris = []
    for (kump, kod), di in item_resipi(rekod).items():
        e = entri(kump, kod)
        if not e:
            baris.append(dict(kumpulan=kump, kod=kod, nama="(tiada dalam kamus)", pada=di, status={m: "tiada dalam kamus" for m in model}))
            continue
        sampai = None
        if teks_draf is not None and e["laluan"] in ("prompt", "anggaran") and e["cari"] and e["cari"] != "." \
                and kump in ("huruf", "bekas", "hiasan"):
            sampai = bool(re.search(e["cari"], teks_draf))
        st = {m: _tahap(e, m, sampai) for m in model}
        baris.append(dict(kumpulan=kump, kod=kod, nama=e["nama"], pada=di, laluan=e["laluan"], sampai_draf=sampai,
                          status={m: s[0] for m, s in st.items()}, bukti={m: s[1] for m, s in st.items()}))
    BOLEH = ("teruji", "teruji (sedikit)", "skrip 5b", "skrip SK06", "skrip langkah 6")
    ringkas = {m: dict(boleh=sum(b["status"][m] in BOLEH for b in baris),
                       anggaran=sum(b["status"][m].startswith("anggaran") for b in baris),
                       tidak=sum(b["status"][m] not in BOLEH and not b["status"][m].startswith("anggaran") for b in baris),
                       jumlah=len(baris)) for m in model}
    return dict(versi=VERSI, model=list(model), ringkas=ringkas, item=baris,
                nota="boleh = teruji atau dibuat skrip 5b; anggaran = masuk prompt sebagai frasa lebih umum; tidak = belum diuji, "
                     "lemah, belum ada laluan, hilang, atau di luar skop v1.3. Bukti = imej kad yang mengandungi frasa itu "
                     "lulus QC A, bukan ujian khusus ciri itu: bukti lemah.")


if __name__ == "__main__":
    if "--borang" in sys.argv:
        for g in KUMPULAN:
            print(g.upper() + ": " + " | ".join("%s = %s" % (e["kod"], e["nama"]) for e in KAMUS.values() if e["kumpulan"] == g))
        sys.exit(0)
    b = bukti()
    for g in KUMPULAN:
        print("== " + g)
        for e in KAMUS.values():
            if e["kumpulan"] != g:
                continue
            bk = b.get((g, e["kod"]), {})
            print("  %-5s %-52s %-9s %s" % (e["kod"], e["nama"][:52], e["laluan"], " ".join(
                "%s %d/%d" % (m, *bk[m]) for m in MODEL if m in bk) or ("kad: %d" % len(bk["kad"]) if bk.get("kad") else "")))
