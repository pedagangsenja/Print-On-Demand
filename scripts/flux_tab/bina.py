"""Tab FLUX (Kedai, 28 Dis 2026): bina gambar kecil + jadual kajian. Keluaran: aset/flux_gambar.json (satu aset) dan stor/<id>.json (data/flux/pek/<id>).
Semua gambar = hasil FLUX kita sendiri; gambar rujukan orang lain dan contoh Etsy TIDAK dimasukkan (dashboard awam)."""
import base64, io, json, os
from PIL import Image
R = '/mnt/project-files/lettering-tangan/'; HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(HERE + '/stor', exist_ok=True); os.makedirs(HERE + '/aset', exist_ok=True)
G = []
def img(kump, id, fail, alt, w=440, q=62, potong=None, **k):
    i = Image.open(R + fail).convert('RGB')
    if potong: i = i.crop(potong)
    if i.width > w: i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS)
    b = io.BytesIO(); i.save(b, 'WEBP', quality=q, method=6)
    G.append(dict(id=id, no=len(G) + 1, kump=kump, alt=alt, w=i.width, h=i.height, src='data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), **k))
# 1 mockup
for n, (f, t) in enumerate([('mockup/TB07-M0497', 'Stay Kindly Strong'), ('mockup-putih/TB20-M1289', 'Meet Every Morning'), ('mockup/TB08-M0102', 'Small Steps Matter'), ('mockup-putih/TB01-M1288', 'Begin Before Ready'), ('mockup/TB05-M0318', 'Write Better Days'), ('mockup-putih/TB03-M1296', 'Rest Then Rise')], 1):
    img('mockup', f'mk{n}', f'tukar-ayat/{f}.jpg', f'Mockup poster "{t}"', w=480, q=60)
# 2 panjang prompt (benih 42 bila ada)
for id, f in [('pendek', 'rehat-pendek'), ('medium', 'rehat-sederhana'), ('panjang', 'rehat-panjang@7'), ('kotak', 'rehat-kotak@7')]:
    img('panjang', 'pj-' + id, f'skrip-tangga/asal/flux3-16_{f}.jpg', f'"brave people rest too", prompt {id}')
# 3 tukar ayat: asal -> baharu
img('tukar', 'tk-brave', 'banding-model/flux3-klein_brave.png', 'Poster asal "Take Brave Steps"')
img('tukar', 'tk-satu', 'tukar-ayat/asal/satu_biasa.png', '"Take Small Steps"'); img('tukar', 'tk-penuh', 'tukar-ayat/asal/penuh_biasa.png', '"Make Bold Plans"')
img('tukar', 'tk-panjang', 'tukar-ayat/asal/panjang_biasa.png', '"Choose Gentle Mornings"')
img('tukar', 'tk-mula0', 'skrip-tangga/asal/flux3-16_mula-kotak.jpg', 'Poster asal "begin messy anyway"'); img('tukar', 'tk-mula', 'tukar-ayat/asal/mula_biasa.png', '"start small today"')
AYAT = 'Begin Before Ready|Trust The Climb|Rest Then Rise|Carry Courage Daily|Write Better Days|Dream Past Doubt|Stay Kindly Strong|Small Steps Matter|Learn Then Leap|Guard Your Calm|Grow Without Rushing|Start Again Today|Lead With Warmth|Let Hope Speak|Finish Strong Anyway|Build What Lasts|Chase Your Light|Breathe Then Begin|Hope Takes Practice|Meet Every Morning'.split('|')
for n, t in enumerate(AYAT, 1): img('duapuluh', f'TB{n:02d}', f'tukar-ayat/20-ayat/TB{n:02d}.png', f'"{t}"', w=300, q=58, teks=t)
# 4 gaya (2 gambar setiap gaya)
SEN = {}
import subprocess
for b in subprocess.run(['git', '-C', '/home/user/Print-On-Demand', 'show', 'origin/gwrrwt:banding-model/senarai.txt'], capture_output=True, text=True, check=True).stdout.splitlines():
    if b.startswith('U'): k, g, t = (x.strip() for x in b.split('|')); SEN[k] = ' '.join(x.strip() for x in t.split('/'))
GAYA = [  # id, nama, 2 gambar, langkah, minit, cara, betul cubaan pertama daripada 10
 ('berus-kering', 'Berus kering', 'U001 U006', 4, 2, 'Prompt sahaja', 9), ('potong-tebal', 'Huruf besar berus', 'U025 U030', 4, 2, 'Prompt sahaja', 10), ('marker-bersudut', 'Marker bersudut', 'U062 U070', 4, 2, 'Prompt sahaja', 10),
 ('papan-tanda', 'Reben papan tanda', 'U043 U046', 8, 3.5, 'Prompt sahaja', 6), ('ikal-padat', 'Ikal padat', 'U091 U097', 8, 3.5, 'Prompt sahaja', 6), ('logo-berat', 'Logo tebal krim', 'U051 U055', 8, 3.5, 'Prompt sahaja', 8),
 ('berus-tebal', 'Berus tebal + titik cat', 'U012 U014', 8, 5, 'Prompt + design kita sebagai contoh', 10), ('logo-marker', 'Logo marker', 'U031 U037', 8, 5, 'Prompt + design kita sebagai contoh', 9), ('skrip-bulat', 'Skrip bulat', 'U072 U079', 8, 5, 'Prompt + design kita sebagai contoh', 10), ('satu-garis', 'Satu garis + hati', 'U085 U090', 8, 5, 'Prompt + design kita sebagai contoh', 10)]
for id, nama, u, *_ in GAYA:
    for k in u.split(): img('gaya', k, f'kajian-model/flux3-100/{k}.png', f'{nama}: "{SEN[k]}"', w=380, q=58, gaya=id)
for k, t in [('FB05', 'soft days strong coffee'), ('FB13', 'Little moments big Magic'), ('FB39', 'soft light slow breakfast'), ('FB21', 'MORE HUGS PLEASE'), ('FB27', 'SNACKS FIRST FEELINGS LATER'), ('FB29', 'BIG DREAMS SOFT HEART')]:
    img('comel', k, f'kajian-model/mockup-gaya-comel/poster-flux3/{k}.jpg', f'Tulisan comel: "{t}"', w=380, q=60)
# 5 had perkataan (helaian 1324 lebar; asal tiada)
S = 1324 / 956
for n, (p, x, y) in enumerate([(4, 12, 117), (8, 327, 117), (16, 642, 117), (20, 12, 631), (30, 327, 631), (40, 642, 631)]):
    img('kata', f'kt{p}', 'kajian-model/4-flux3-had-perkataan.jpg', f'Poster {p} patah perkataan', w=420, potong=[round(v * S) for v in (x, y, x + 302, y + 453)])
# 6 model
for f, n in [('flux3-klein', 'FLUX 3 Klein'), ('moss-image', 'MOSS-Image'), ('qwen-image', 'Qwen-Image-2512'), ('z-image', 'Z-Image-Turbo'), ('ming-image', 'Ming-Image-0.2'), ('nano-banana-3', 'Nano Banana 3'), ('flux2-klein', 'FLUX.2 klein 4B')]:
    img('model', 'md-' + f, f'banding-model/{f}_going.png', f'{n}: "Keep going You are close"', w=380, teks=n)
json.dump(G, open(HERE + '/aset/flux_gambar.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(G), 'gambar', os.path.getsize(HERE + '/aset/flux_gambar.json') // 1024, 'KB')

def tulis(id, no, tajuk, baris):
    for n, r in enumerate(baris, 1): r.setdefault('no', n); r.setdefault('id', f'{id}{n}')
    d = dict(id=id, no=no, bilangan=len(baris), baris=json.dumps(baris, ensure_ascii=False, separators=(',', ':')))
    s = json.dumps(d, ensure_ascii=False); open(f'{HERE}/stor/{id}.json', 'w').write(s); print(id, len(baris), len(s))
R3 = 'https://huggingface.co/black-forest-labs/'
tulis('angka', 1, '', [
 dict(id='seratus', betul=88, semua=100, label='100 ayat, 10 gaya'), dict(id='tukar', betul=16, semua=20, label='Tukar ayat, satu gaya'), dict(id='comel', betul=14, semua=14, label='Tulisan comel'),
 dict(id='masa', betul=2, semua=11, label='Minit segambar'), dict(id='kos', betul=0, semua=0, label='Kos model (RM)'), dict(id='kemas', betul='28 Dis 2026', semua=0, label='Dikemas kini')])
tulis('ukur', 2, '', [dict(jenis=j, ayat=a, benih=b, dakwat=d, naik=n) for j, a, b, d, n in [
 ('pendek', 'cool', 42, 18.6, 15), ('pendek', 'cool', 7, 17.7, 14), ('pendek', 'brave', 42, 14.3, None), ('pendek', 'brave', 7, 13.5, 14), ('medium', 'cool', 42, 10.9, 18), ('medium', 'cool', 7, 11.7, 18), ('medium', 'brave', 42, 10.0, 17), ('medium', 'brave', 7, 9.9, 19),
 ('panjang', 'cool', 42, 11.8, 18), ('panjang', 'cool', 7, 15.5, 17), ('panjang', 'brave', 42, 9.3, 17), ('panjang', 'brave', 7, 13.8, 20), ('kotak', 'cool', 42, 9.1, 16), ('kotak', 'cool', 7, 8.0, 17), ('kotak', 'brave', 7, 11.4, 16)]])
tulis('panjang', 3, '', [dict(id='pendek', nama='Pendek', patah=19, hasil='Huruf terlalu tebal, susunan kadang lari', guna='Jangan guna'), dict(id='medium', nama='Medium', patah=83, hasil='Hampir sama dengan contoh, susunan 4/4 betul', guna='Kalau taip sendiri'),
 dict(id='panjang', nama='Panjang', patah=262, hasil='Hampir sama, tetapi tebal huruf berubah-ubah', guna='Boleh'), dict(id='kotak', nama='Panjang + kotak', patah=360, hasil='Tebal dan kedudukan paling dekat dengan contoh', guna='Untuk design jualan')])
MED = ('Hand-lettered quote print, black brush-pen ink on plain white paper, seen straight on. Casual lowercase brush handwriting reads, one word on each line, "[AYAT, SATU PERKATAAN SATU BARIS]". Every word climbs steeply from lower left to upper right at about twenty degrees, and each line starts a little further to the right than the line above. '
       'Narrow letters, medium-thick strokes of nearly even thickness, blunt slightly ragged stroke ends, a quick upward flick on the last letter. Wide empty white margins on all sides.')
COM = ('Hand-lettered quote print by a modern lettering artist, cute and cozy, solid black ink on plain white paper, scanned flat. The lettering reads, in three short centered lines, "[AYAT]". The letters are wide friendly capitals drawn with one thick round-tipped marker. '
       'All lines use the same letter height and the same stroke thickness, so a short word makes a short line and a long word makes a long line. The letters sit close together and hop slightly up and down, each tilted a few degrees, and the lines sit close together. The whole block is about two thirds as wide as the page, with wide empty space on every side. '
       'One small solid heart sits beside the last word. Every letter is one solid flat black shape with smooth clean edges.')
TUK = ('In the reference image, change the text "[BARIS LAMA]" to "[BARIS BAHARU]" and center align it, and maintain the exact font typographic style, character spacing, colors, and style. (Ulang ayat ini bagi setiap baris.) Keep the rest of the image completely unchanged, preserving the backdrop, art, and all other text.')
tulis('prompt', 4, '', [dict(id='skrip', nama='Skrip berus condong', bila='Ayat 3 hingga 4 baris, satu perkataan satu baris', teks=MED), dict(id='comel', nama='Tulisan comel', bila='Gaya macam font cute; tukar bentuk huruf ikut suka', teks=COM), dict(id='tukar', nama='Tukar ayat poster siap', bila='Beri poster asal sebagai gambar pertama; bilangan baris mesti sama', teks=TUK)])
tulis('gaya', 5, '', [dict(id=i, nama=n, langkah=l, minit=m, cara=c, betul=b, semua=10) for i, n, _, l, m, c, b in GAYA] + [dict(id='comel', nama='Tulisan comel', langkah=8, minit=5, cara='Prompt sahaja', betul=14, semua=14)])
tulis('kata', 6, '', [dict(id=f'k{p}', patah=p, betul=b, nota=n) for p, b, n in [(4, 'ya', 'Paling kuat'), (8, 'ya', 'Kuat'), (16, 'ya', 'Masih senang dibaca'), (20, 'ya', 'Mula penuh'), (30, 'ya', 'Padat'), (40, 'tidak', 'Satu baris berulang')]])
tulis('silap', 7, '', [dict(silap=s, elak=e) for s, e in [
 ('"Every" jadi "Bvery"; L dan H dapat palang di atas', 'Terangkan bentuk E, L dan H dalam prompt, atau tukar benih'), ('Baris panjang yang dibesarkan jadi salah eja', 'Baris besar 10 huruf atau kurang, baris lain 14 atau kurang'), ('FLUX melukis kaki, kasut atau tangga', 'Jangan guna kata leg, kick, feet, hand, staircase'),
 ('Huruf comel jadi gemuk dan sempit', 'Minta semua baris sama tinggi dan blok dua pertiga lebar kertas'), ('Perkataan daripada gambar contoh terikut', 'Guna design kita sendiri, dan elak perkataan yang sama dengan contoh'), ('Hasil nampak macam font biasa', 'Tulis prompt 80 patah atau lebih. Sebut apa yang ada, bukan apa yang tiada'),
 ('Satu huruf nampak macam huruf lain (Wild Heart)', 'Baca setiap gambar dengan mata sebelum dijual')]])
tulis('model', 8, '', [dict(nama=n, masa=m, minit=v, jual=j, hasil=h) for n, m, v, j, h in [
 ('FLUX 3 Klein', '2 hingga 11 min', 6, 'Ya, bersyarat', 'Terbaik: garis berus nyata, baris saling mengunci'), ('MOSS-Image (4 langkah)', '4 min', 4, 'Ya', 'Paling dekat dengan FLUX 3: tebal dan kemas'), ('SenseNova-U1.6', '1.5 hingga 2.5 min', 2, 'Ya', 'Sandaran paling laju'), ('LongCat-Image-Turbo', '3 min', 3, 'Ya', 'Garis berus baik, susunan biasa'),
 ('NitroFusion2', '2 min', 2, 'Ya', 'Ringkas, macam font'), ('Qwen-Image-2512', '17 hingga 23 min', 20, 'Ya', 'Cantik, ekor huruf panjang, tetapi lambat'), ('Z-Image-Turbo', '11 hingga 14 min', 12, 'Ya', 'Kemas, kurang rasa berus'), ('Ming-Image-0.2', '10 min', 10, 'Ya', 'Berus kasar yang kuat, skrip ringkas'),
 ('Nano Banana 3', '30 saat', .5, 'Ikut terma Google', 'Sangat kemas, tetapi ada kuota dan guna akaun Google'), ('HiDream-O1', '30 min', 30, 'Ya', 'Skrip nipis biasa, latar hitam jadi hijau'), ('FLUX.2 klein 4B', '4 hingga 6 min', 5, 'Ya', 'Salah eja 2 daripada 10; guna untuk bilik, bukan huruf')]])
tulis('versi', 9, '', [dict(nama=n, keluar=k, jual=j, tona=t, guna=g, bukti=b, url=u) for n, k, j, t, g, b, u in [
 ('FLUX 3 Image Klein', '13 Okt 2026', 'Boleh jual', 'ok', 'Huruf poster. Percuma jika hasil jualan bawah US$5 juta setahun; semak setiap gambar sebelum terbit.', 'Rasmi', 'https://huggingface.co/unsloth/flux-3-image-klein/blob/main/LICENSE.md'),
 ('FLUX.2 klein 4B', '14 Jan 2026', 'Boleh jual', 'ok', 'Bilik My mockup.', 'Rasmi', R3 + 'FLUX.2-klein-4B'), ('FLUX.1 schnell', '31 Jul 2024', 'Boleh jual', 'ok', 'Tak dipakai, versi lama.', 'Rasmi', R3 + 'FLUX.1-schnell'),
 ('FLUX 3 Image (penuh)', '1 Okt 2026', 'Berbayar', 'warn', 'Belum diuji. Kira-kira US$0.04 (768 px) hingga US$0.61 (4K) segambar.', 'Pihak ketiga', 'https://openrouter.ai/black-forest-labs/flux-3-image/pricing'),
 ('FLUX.2 dev, FLUX.2 klein 9B', '2025 hingga 2026', 'Bukan untuk jualan', 'bad', 'Jangan guna.', 'Rasmi', R3 + 'FLUX.2-dev'), ('FLUX.1 dev, Kontext, Krea, Fill', '2024 hingga 2025', 'Bukan untuk jualan', 'bad', 'Jangan guna.', 'Rasmi', R3 + 'FLUX.1-dev'),
 ('FLUX 4, FLUX 5', 'Belum wujud', 'Tiada', '', 'Tiada dalam senarai rasmi pada 28 Dis 2026. FLUX 3.1 pernah disebut, tetapi tak dapat disahkan.', 'Rasmi', 'https://huggingface.co/black-forest-labs/models')]])
tulis('cetak', 10, '', [dict(cara=c, tepi=t, lulus=l, masa=m, nota=n) for c, t, l, m, n in [
 ('Besarkan biasa', 8.05, 'tidak', 'Beberapa saat', 'Kabur'), ('Besarkan 4x dengan AI sahaja', 2.83, 'tidak', '16 min', 'Masih lembut'), ('4x dengan AI + garis vektor', 1.12, 'ya', '17 min', 'Garis berus kekal'), ('Garis vektor sahaja', 1.12, 'ya', 'Beberapa saat', 'Garis berus halus hilang'), ('Hitam rata + vektor', 1.12, 'ya', '5 saat', 'Untuk skrip berus condong')]])
tulis('belum', 11, '', [dict(perkara=p, siapa=s) for p, s in [('Semak tanda dagangan setiap ayat sebelum dijual', 'Claude'), ('Fail cetak 5 saiz: baru 1 ayat siap, saiz 24x36 sahaja', 'Tunggu Azim pilih ayat'), ('Jadikan skrip berus condong seed baharu', 'Tunggu Azim'), ('Simpan gambar ujian di A atau SNC', 'Tunggu Azim'), ('Cetak satu poster sebenar untuk lihat mutu', 'Belum dirancang')]])
