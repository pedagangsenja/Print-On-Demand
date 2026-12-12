# Potong kaki laman daripada gambar troli/checkout dan simpan WEBP ke /tmp/statik/out/statik/.
# Guna: python3 -I potong.py telefon-troli=1508 telefon-checkout=2064 desktop-troli=1202 desktop-checkout=1478
# (nombor = kedudukan kaki laman dalam px CSS yang dicetak oleh troli.js)
import os, sys
from PIL import Image
T = '/tmp/statik/troli/'; O = '/tmp/statik/out/statik/'
os.makedirs(O, exist_ok=True)
cut = dict((a.split('=')[0], float(a.split('=')[1])) for a in sys.argv[1:])
for f in sorted(os.listdir(T)):
    if not f.endswith('.png'):
        continue
    n = f[:-4]; im = Image.open(T + f).convert('RGB')
    s = im.width / (1280 if n.startswith('desktop') else 390)  # skala peranti
    if n in cut:
        im = im.crop((0, 0, im.width, int(cut[n] * s)))
    im.save(O + n + '.webp', quality=82, method=6)
    print(n, im.size)
