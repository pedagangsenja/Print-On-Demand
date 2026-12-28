"""Tab "Pembeli" (Kedai, 28 Dis 2026): tiga kajian (jenis pembeli, personality, pencetus beli) dalam satu cerita ringkas.
Keluaran: stor/<id>.json -> data/pembeli/pek/<id> (satu jadual setiap baris, JSON dalam medan baris) dan stor/gambar/<id>.json -> data/pembeli/gambar/<id>.
Kemas kini selepas laporan kedua pencetus beli: ubah 'pencetus', 'yakin' dan 'kemas' di bawah, jalankan semula, tulis semula baris itu sahaja."""
import base64, io, json, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = '/mnt/project-files/riset-pasaran/'
os.makedirs(H + '/stor/pek', exist_ok=True); os.makedirs(H + '/stor/gambar', exist_ok=True)

def tulis(id, no, baris):
    for n, r in enumerate(baris, 1): r.setdefault('no', n); r.setdefault('id', f'{id}{n}')
    json.dump(dict(id=id, no=no, bilangan=len(baris), baris=json.dumps(baris, ensure_ascii=False, separators=(',', ':'))), open(f'{H}/stor/pek/{id}.json', 'w'), ensure_ascii=False); print(id, len(baris))

def gambar(id, no, fail, alt, w, q=70):
    i = Image.open(f'{H}/gambar/{fail}').convert('RGB'); i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); b = io.BytesIO(); i.save(b, 'WEBP', quality=q, method=6)
    json.dump(dict(id=id, no=no, alt=alt, w=i.width, h=i.height, src='data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()), open(f'{H}/stor/gambar/{id}.json', 'w')); print(id, i.size, b.tell() // 1024, 'KB')

tulis('kemas', 1, [dict(id='tarikh', teks='28 Dis 2026', nota='Font, warna dan mockup dikemas kini selepas laporan kedua, 29 Dis.')])
tulis('ringkas', 2, [
 dict(id='siapa', soal='Siapa yang beli?', jawab='Wanita muda, paling banyak untuk ruang sendiri.', nota='Selepas itu untuk anak dan untuk hadiah.', yakin=2),
 dict(id='suka', soal='Apa yang mereka suka?', jawab='Satu gaya, dan mereka setia pada gaya itu.', nota='Pembeli minimalist cenderung beli minimalist lagi.', yakin=2),
 dict(id='kenapa', soal='Apa yang buat mereka beli?', jawab='Ayatnya. Kesan font belum jelas.', nota='Ayat yang menyuruh orang laku separuh sahaja.', yakin=3)])
# untuk siapa dan di mana: kumpulan m = poster motivasi, s = semua poster ayat (peratus ulasan yang memberi petunjuk)
tulis('untuk', 3, [dict(id='diri', nama='Diri sendiri', m=44, s=51), dict(id='anak', nama='Anak atau cucu', m=21, s=24), dict(id='hadiah', nama='Hadiah orang dewasa', m=21, s=18), dict(id='kerja', nama='Tempat kerja', m=14, s=6.5)])
tulis('tempat', 4, [dict(id='pejabat', nama='Pejabat atau meja kerja', m=39, s=17), dict(id='kelas', nama='Kelas', m=15, s=6), dict(id='air', nama='Bilik air', m=8, s=17), dict(id='banak', nama='Bilik anak', m=8, s=9), dict(id='tidur', nama='Bilik tidur', m=7, s=8), dict(id='dapur', nama='Dapur', m=None, s=15), dict(id='nursery', nama='Bilik bayi', m=None, s=10), dict(id='tamu', nama='Ruang tamu', m=None, s=3.5)])
tulis('premis', 5, [dict(id='guru', nama='Cikgu sekolah', n=566, beli='Poster kelas dan ayat semangat murid'), dict(id='terapis', nama='Terapis dan kaunselor', n=187, beli='Ayat menenangkan'), dict(id='sekolah', nama='Kaunselor sekolah', n=82, beli='Ayat menenangkan, dalam set'),
 dict(id='taska', nama='Pemilik taska', n=18, beli='Poster huruf dan peta, bukan ayat motivasi'), dict(id='kopi', nama='Pemilik kedai kopi', n=15, beli='136 orang lagi beli untuk sudut kopi di rumah'), dict(id='makan', nama='Pemilik kedai makan', n=10, beli='Poster dapur dibeli untuk dapur rumah'), dict(id='gim', nama='Pemilik gym', n=0, beli='59 orang beli untuk gym di rumah')])
tulis('gaya4', 6, [dict(id='moody', nama='Moody', rasa='Gelap, macam malam'), dict(id='cottage', nama='Cottage', rasa='Lembut, macam rumah desa'), dict(id='minimalist', nama='Minimalist', rasa='Kosong, sikit perkataan'), dict(id='farmhouse', nama='Farmhouse', rasa='Tebal, macam papan tanda')])
tulis('fakta', 7, [
 dict(id='setia', besar='1.35 kali', teks='lebih kerap beli gaya yang sama, berbanding pilihan rawak. Diuji pada 5,308 pembeli Etsy.', buat='Kumpulkan poster satu gaya, supaya pembeli mudah ambil yang kedua.'),
 dict(id='poster', besar='70%', teks='rasa satu pin datang daripada poster. Bilik menyumbang 13% hingga 22% sahaja.', buat='Pilih gaya poster dahulu, kemudian bilik yang sama rasa.'),
 dict(id='cottage', besar='10% ke 30%', teks='bahagian Cottage dalam poster popular Etsy, dari yang lama ke yang baharu.', buat='Kita ada 280 bilik Cottage tetapi belum ada satu pun seed Cottage.')])
tulis('pencetus', 8, [
 dict(id='ayat', nama='Ayat', yakin=3, kesan='Paling kuat', dapat='Di kedai yang sama, satu ayat boleh laku 9 kali ganda jualan biasa. Ayat lain hanya 0.1 kali.', buat='Pilih ayat dahulu, sebelum font dan warna.'),
 dict(id='warna', nama='Warna dan gaya', yakin=2, kesan='Ada kesan', dapat='Poster bertajuk "colorful" laku 1.4 kali. Fail digital bertajuk "minimalist" laku 0.7 kali.', buat='Tambah poster berwarna. Jangan bergantung pada minimalist sahaja.'),
 dict(id='mockup', nama='Mockup', yakin=1, kesan='Belum jelas', dapat='Sandar di lantai, atas rak atau di dinding: tiada beza jelas. 90% gambar yang pembeli hantar menunjukkan poster berbingkai.', buat='Tunjukkan poster berbingkai, dan gambar mesti sama dengan produk sebenar.'),
 dict(id='font', nama='Font', yakin=1, kesan='Belum jelas', dapat='Hanya 0.4% ulasan pembeli menyebut font. Belum ada gaya font yang jelas menang.', buat='Pilih font yang senang dibaca dan sama gaya dengan poster.')])
tulis('jenisayat', 9, [
 dict(id='tenang', kump='ya', nama='Menenangkan', kesan='Pelawat 39% lebih kerap membeli', contoh="it's okay to not be okay"), dict(id='optimis', kump='ya', nama='Harapan', kesan='Pelawat 31% lebih kerap membeli', contoh="what's the best that could happen"), dict(id='lucu', kump='ya', nama='Lucu', kesan='Pelawat 20% lebih kerap membeli', contoh='more espresso less depresso'),
 dict(id='arahan', kump='tidak', nama='Arahan (menyuruh orang)', kesan='Laku separuh sahaja', contoh='believe in yourself'), dict(id='lagu', kump='tidak', nama='Lirik lagu dan dialog filem', kesan='Laku 0.6 kali, dan ada risiko hak cipta', contoh='')])
A = {x['q']: x for x in json.load(open(R + 'pencetus-beli/data/ayat-248-prestasi.json'))}
AY = [('more espresso less depresso', 'Lucu'), ('the chef was cute would eat here again', 'Lucu'), ('better every day', 'Pernyataan'), ("it's okay to not be okay", 'Menenangkan'), ('progress over perfection', 'Pernyataan'), ("for what it's worth", 'Pernyataan'),
      ('good vibes only', 'Klise'), ('trust the process', 'Arahan'), ('follow your dreams', 'Arahan'), ('believe in yourself', 'Arahan')]
tulis('ayat', 10, [dict(id=f'a{n:02d}', ayat=q, jenis=j, kali=round(A[q]['smr'], 2), lo=round(A[q]['lo'], 2), hi=round(A[q]['hi'], 2), poster=A[q]['n'], kedai=A[q]['kedai'], ulasan=A[q]['O']) for n, (q, j) in enumerate(AY, 1)])
tulis('tukar', 11, [dict(dari='Never give up', ke='Slow is still progress'), dict(dari='Follow your dreams', ke='Small steps matter'), dict(dari='Believe in yourself', ke='I am learning as I go'), dict(dari='Stay positive', ke="It's okay to have slow days")])
tulis('sasaran', 12, [
 dict(id='s1', nama='Ibu, untuk bilik anak', siapa='Ibu berumur 25 hingga 44', gaya='Colorful atau Whimsical', ayat='Pernyataan berani untuk anak, seperti "i am kind" (laku 2.7 kali)', bilik='Bilik anak dan bilik main', bentuk='Dua pertiga beli digital. Hampir 3 daripada 10 beli set.', masa='Januari dan Julai', kurang='Kita ada 1 seed gaya ini, dan belum ada satu pun mockup bilik anak.',
      sebab='21% poster motivasi dibeli untuk anak atau cucu. Dalam carian "bilik anak lelaki" di Etsy, 14% poster teratas disukai ramai. Untuk carian motivasi umum, 3.6% sahaja.'),
 dict(id='s2', nama='Wanita muda, untuk bilik sendiri', siapa='Wanita 18 hingga 24: bilik tidur, dorm, apartmen pertama', gaya='Girly', ayat='Pendek dan manis, atau lucu', bilik='Bilik tidur dan dorm', bentuk='Pelajar dorm: 83% beli digital, 28% beli set', masa='Jun hingga Ogos. Dorm memuncak pada Ogos.', kurang='Kita ada 220 bilik Girly tetapi 1 seed Girly sahaja.',
      sebab='47% pencari hiasan bilik di Pinterest berumur 18 hingga 24. Mereka cari "aesthetic", "preppy" dan pink. Antara 12 gaya, peminat Girly paling muda.'),
 dict(id='s3', nama='Pekerja, untuk meja kerja', siapa='Wanita 25 hingga 44, di pejabat atau kerja dari rumah. Termasuk ketua pasukan.', gaya='Modern atau Minimalist', ayat='Kemajuan sikit demi sikit, seperti "better every day" (laku 5.7 kali). Elakkan "hustle" dan "boss".', bilik='Meja kerja dan pejabat', bentuk='70% beli digital', masa='Januari, Februari dan Ogos', kurang='Seed sudah cukup (28), tetapi mockup pejabat hanya 25 daripada 1,605.',
      sebab='Pejabat ialah tempat nombor satu poster motivasi digantung (39%). Tetapi poster yang tajuknya sebut "home office" laku 0.83 kali sahaja, jadi jangan bergantung pada perkataan itu.'),
 dict(id='s4', nama='Kaunselor, terapis dan cikgu', siapa='Wanita yang hias bilik kaunseling, klinik atau kelas', gaya='Cottage atau Minimalist, warna lembut', ayat='Menenangkan, seperti "it\'s okay to not be okay" (laku 3.5 kali)', bilik='Sudut duduk yang tenang, kelas', bentuk='Hampir semua digital: cikgu 96%, terapis 83%', masa='Julai hingga September', kurang='Belum ada mockup kelas atau klinik. Cikgu biasa bayar $5.48, fail digital kita $9.90.',
      sebab='Saingan rendah: carian "pejabat kaunselor" ada 1,803 poster sahaja dan 14.2% poster teratas disukai ramai. Motivasi umum ada 167,918 poster dan 3.6%.')])
tulis('yakin', 13, [
 dict(tahap=3, dapat='Ayat arahan laku kira-kira separuh', sebab='248 ayat dibanding dalam kedai yang sama, 9,709 poster'), dict(tahap=3, dapat='Umur dan musim pencari di Pinterest', sebab='Data rasmi Pinterest Amerika, 2026'),
 dict(tahap=2, dapat='Untuk siapa dan di mana poster digantung', sebab='Hanya 27% ulasan sebut perkara ini'), dict(tahap=2, dapat='Pembeli setia pada satu gaya', sebab='5,308 pembeli, tetapi gaya dilabel oleh Claude'), dict(tahap=2, dapat='Kesan warna dan gaya', sebab='Dikira daripada perkataan dalam tajuk, bukan gambar'),
 dict(tahap=1, dapat='Kesan font dan mockup', sebab='Sampel kecil. 1,170 gambar poster diperiksa pada 29 Dis'), dict(tahap=1, dapat='Gaya untuk setiap sasaran pembeli', sebab='Padanan Claude daripada tiga kajian, belum diuji di kedai kita')])
J = json.load(open(R + 'pembeli/jenis_pembeli.json')); BL = {'Ogo': 'Ogos'}
tulis('jenis', 14, [dict(id=r['id'], kump=r['kumpulan'][3:], nama=r['nama'], contoh=r['contoh'], padan=r['padan'], masa=', '.join(BL.get(m, m) for m in (r.get('pin_semua') or {}).get('puncak') or []) or None) for r in J])
tulis('kumpremis', 15, [dict(nama=a, n=n, siapa=s) for a, n, s in [('Pendidikan', 754, 'Cikgu, kaunselor sekolah, pustakawan, pengetua, taska'), ('Pejabat', 299, 'Pekerja di meja, ketua pasukan, HR, perniagaan kecil'), ('Kesihatan', 251, 'Terapis, klinik, hospital, klinik gigi'), ('Kedai dan perkhidmatan', 123, 'Studio foto, butik, Airbnb, pereka dalaman'), ('Komuniti', 91, 'Gereja, NGO, bomba, polis'), ('Kecantikan', 49, 'Salun rambut, spa, salun kuku'), ('Makanan dan minuman', 33, 'Kedai kopi, restoran, bar'), ('Kecergasan', 22, 'Studio yoga, studio tarian. Pemilik gym: tiada')]])
tulis('sumber', 16, [
 dict(nama='Jenis pembeli', apa='74,395 ulasan poster di Etsy, 408 carian rasmi Pinterest, 63 jenis carian Etsy (28,496 poster). Pemilik premis: 257 carian Pinterest lagi.'),
 dict(nama='Personality', apa='636 poster popular Etsy, 5,308 pembeli Etsy, carian rasmi Pinterest. Label gaya ditanda dengan mata Claude, 76% sama bila disemak kali kedua.'),
 dict(nama='Pencetus beli', apa='161 kedai Etsy, 127,113 poster, 145,326 ulasan. Satu ulasan lebih kurang 10 jualan. 247 gambar sebenar daripada pembeli.')])
for n, (id, f, a, w) in enumerate([('s1', 's1.jpg', 'Poster "Brave Little Heart" bersandar di dinding kuning', 640), ('s2', 's2.jpg', 'Poster "More Hugs Please" di atas katil dorm merah jambu', 640), ('s3', 's3.jpg', 'Poster "Small Steps Matter" di atas meja kerja', 640), ('s4', 's4.jpg', 'Poster "Slow is still progress" di sudut duduk yang tenang', 640),
   ('moody', 'g-moody.png', '"Home sweet home" gaya Moody', 560), ('cottage', 'g-cottage.png', '"Home sweet home" gaya Cottage', 560), ('minimalist', 'g-minimalist.png', '"Home sweet home" gaya Minimalist', 560), ('farmhouse', 'g-farmhouse.png', '"Home sweet home" gaya Farmhouse', 560)], 1): gambar(id, n, f, a, w)
