"""Ujian peraturan teks produk (30 Dis 2026): python3 uji_teks.py. Tiada rangkaian, tiada apa ditulis."""
import copy
import teks as T

LAMA = T.baca()
A1 = {"bentuk": "B", "fakta": "one word on black, set off to one side in white letters",
      "blok": [["Come closer", "From the door you see one word on black, set off to one side in white letters. The meaning is at the bottom, and it is tiny on purpose. You have to walk up to it. Most people do, sooner or later, usually while they’re waiting for you to find your keys. Then they read it and go quiet for a second, and you get to watch that happen again and again."]]}


def uji(nama, ubah, harap):
    s = copy.deepcopy(LAMA)
    s['uji-satu'] = copy.deepcopy(A1)
    slug = ubah(s) or 'uji-satu'
    bad = ' | '.join(T.semak_teks(slug, s))
    ok = (harap in bad) if harap else not bad
    print('LULUS' if ok else 'GAGAL', nama, '->', bad[:150] or 'tiada masalah')
    return ok


def tukar(kunci, nilai):
    return lambda s: s['uji-satu'].update({kunci: nilai})


def tambah(teks):
    def f(s):
        s['uji-satu']['blok'][0][1] += teks
    return f


def salin(s):
    s['uji-satu']['blok'][0][1] = LAMA['calm-be-still'][0][1]


def format_lama(s):
    s['uji-satu'] = LAMA['calm-be-still']


def dua(s):
    s['uji-dua'] = {**copy.deepcopy(A1), 'blok': [['Lain', 'Lain sekali. ' + A1['blok'][0][1]]]}
    return 'uji-dua'


hasil = [not T.semak_teks(s, LAMA) or print(T.semak_teks(s, LAMA)) for s in LAMA]
print('LULUS' if all(hasil) else 'GAGAL', len(hasil), 'produk lama')
hasil += [
    uji('teks baharu betul', lambda s: None, ''),
    uji('format lama bagi produk baharu', format_lama, 'produk baharu mesti'),
    uji('bentuk tidak wujud', tukar('bentuk', 'Z'), 'produk baharu mesti'),
    uji('terlalu pendek untuk bentuk', tukar('bentuk', 'F'), 'perkataan, bentuk F'),
    uji('bilangan bahagian salah', tukar('bentuk', 'D'), 'perlu 3-3 bahagian'),
    uji('tempat gantung', tambah(' Hang it over the desk.'), 'tempat gantung'),
    uji('hadiah', tambah(' Give this to a friend.'), 'hadiah'),
    uji('ayat iklan', tambah(' A timeless piece.'), 'lapuk'),
    uji('fakta tiada dalam teks', tukar('fakta', 'big red letters on a cream background'), '"fakta" mesti frasa'),
    uji('fakta bukan perkara nampak', tukar('fakta', 'Then they read it and go quiet for a second'), 'perkara yang nampak'),
    uji('teks disalin', salin, 'teks sama dengan calm-be-still'),
    uji('bentuk sama berturut', dua, 'baru dipakai oleh uji-satu'),
    uji('fakta sama', dua, 'sudah ada dalam teks produk lain'),
    uji('perkataan format', tambah(' Print it.'), 'tidak sesuai bagi kedua-dua format'),
]
raise SystemExit(0 if all(hasil) else 1)
