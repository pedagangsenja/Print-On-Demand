"""Helaian banding: gambar setiap model sebelah-menyebelah, nama model dan lesen di atas setiap gambar.

guna: python helaian.py <keluar.jpg> "<ayat>" <gambar>::<nama model>::<lesen> ...
"""
import sys

from PIL import Image, ImageDraw, ImageFont

FON = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
LEBAR, SELA, KEPALA, LAJUR = 620, 36, 132, 4


def fon(saiz, tebal=False):
    return ImageFont.truetype(FON % ("-Bold" if tebal else ""), saiz)


def muat(d, teks, saiz, tebal):
    while d.textlength(teks, fon(saiz, tebal)) > LEBAR and saiz > 16:
        saiz -= 1
    return fon(saiz, tebal)


def helaian(keluar, ayat, sel):
    tinggi = LEBAR * 3 // 2
    lajur = min(LAJUR, len(sel))
    baris = -(-len(sel) // lajur)
    im = Image.new("RGB", (SELA + lajur * (LEBAR + SELA), 130 + baris * (KEPALA + tinggi + SELA)), (244, 243, 240))
    d = ImageDraw.Draw(im)
    d.text((SELA, 36), f"Ayat sama, model berlainan: {ayat}", font=fon(38, True), fill=(20, 20, 20))
    for i, (fail, nama, lesen) in enumerate(sel):
        x = SELA + (i % lajur) * (LEBAR + SELA)
        y = 130 + (i // lajur) * (KEPALA + tinggi + SELA)
        d.text((x, y), nama, font=muat(d, nama, 46, True), fill=(20, 20, 20))
        d.text((x, y + 66), lesen, font=muat(d, lesen, 28, False), fill=(90, 90, 90))
        g = Image.open(fail).convert("RGB")
        g.thumbnail((LEBAR, tinggi), Image.LANCZOS) if g.width > LEBAR else None
        if g.width < LEBAR:
            g = g.resize((LEBAR, round(g.height * LEBAR / g.width)), Image.LANCZOS)
        latar = Image.new("RGB", (LEBAR, tinggi), g.getpixel((3, 3)))
        latar.paste(g, ((LEBAR - g.width) // 2, (tinggi - g.height) // 2))
        im.paste(latar, (x, y + KEPALA))
    im.save(keluar, quality=92)
    print(keluar, im.size)


if __name__ == "__main__":
    helaian(sys.argv[1], sys.argv[2], [s.split("::") for s in sys.argv[3:]])
